import asyncio
import uuid
import subprocess
import urllib.request
import json
from urllib.parse import urlparse
from playwright.async_api import async_playwright


class BrowserController:

    def __init__(self):

        self.playwright = None
        self.browser = None
        self.page = None

        self.elements = {}
        self.discovery_url = None
    def check_cdp_connection(self):

        try:

            with urllib.request.urlopen(
                "http://127.0.0.1:9222/json/version",
                timeout=2
            ) as response:

                data = json.load(response)

                return bool(data.get("webSocketDebuggerUrl"))

        except Exception:

            return False


    async def ensure_brave_running(self):

        if await asyncio.to_thread(self.check_cdp_connection):

            print("Existing Brave CDP connection detected!")

            return

        print("Checking Brave processes...")

        result = await asyncio.to_thread(
            subprocess.run,
            ["tasklist", "/FI", "IMAGENAME eq brave.exe"],
            capture_output=True,
            text=True
        )

        if result.returncode != 0:

            raise RuntimeError("Could not check Brave processes.")

        if "brave.exe" in result.stdout.lower():

            raise RuntimeError(
                "Brave is running without CDP. "
                "Close Brave normally and restart Charlie."
            )

        print("Launching Brave automatically...")

        subprocess.Popen([
            r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
            "--remote-debugging-port=9222",
            "--remote-debugging-address=127.0.0.1",
            "--profile-directory=Default"
        ])

        for attempt in range(30):

            if await asyncio.to_thread(self.check_cdp_connection):

                print("Brave CDP connection established!")

                return

            await asyncio.sleep(1)

        raise RuntimeError(
            "Brave remote debugging connection timed out."
        )
    # ==============================
    # START BROWSER
    # ==============================

    async def start(self):

        await self.ensure_brave_running()

        self.playwright = await async_playwright().start()

        try:

            self.browser = (
                await self.playwright.chromium.connect_over_cdp(
                    "http://127.0.0.1:9222",
                    timeout=15000
                )
            )

            if not self.browser.contexts:

                raise RuntimeError(
                    "No existing Brave browser context found."
                )

            self.context = self.browser.contexts[0]

            self.page = await self.context.new_page()

            self.page.set_default_timeout(10000)

            print("Charlie connected to existing Brave!")

            print("Existing browser session connected.")

            print("Charlie tab created successfully!")

        except Exception as error:

            await self.playwright.stop()

            self.playwright = None

            raise RuntimeError(
                f"Could not connect to Brave: {error}"
            ) from error
    # ==============================
    # OPEN WEBSITE
    # ==============================

    async def open_website(self, url: str):

        parsed = urlparse(url)

        if (
            parsed.scheme not in ("http", "https")
            or not parsed.hostname
            or parsed.username
            or parsed.password
        ):

            raise ValueError(
                "Only valid HTTP and HTTPS URLs are allowed."
            )

        if self.page is None:

            raise RuntimeError(
                "Browser has not been started."
            )

        self.elements.clear()
        self.discovery_url = None

        await self.page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=30000
        )

        return {
            "status": "success",
            "url": self.page.url,
            "title": await self.page.title()
        }

    # ==============================
    # DISCOVER PAGE ELEMENTS
    # ==============================

    async def discover_elements(self):

        if self.page is None:

            raise RuntimeError(
                "Browser has not been started."
            )

        self.elements.clear()

        self.discovery_url = self.page.url

        selectors = (
            "button, "
            "a[href], "
            "input, "
            "textarea, "
            "select, "
            "[role='button'], "
            "[role='link'], "
            "[role='searchbox'], "
            "[role='textbox'], "
            "[role='combobox'], "
            "[role='menuitem'], "
            "[role='tab'], "
            "[contenteditable='true']"
        )

        locator = self.page.locator(selectors)

        handles = await locator.element_handles()

        discovered = []

        for handle in handles[:500]:

            try:

                if not await handle.is_visible():

                    continue

                if not await handle.is_enabled():

                    continue

                info = await handle.evaluate("""
                    element => {

                        const tag =
                            element.tagName.toLowerCase();

                        const type =
                            element.getAttribute("type") || "";

                        const autocomplete =
                            element.getAttribute("autocomplete") || "";

                        const sensitive =
                            type === "password" ||
                            type === "hidden" ||
                            /password|one-time-code|cc-/i.test(
                                autocomplete
                            );

                        if (sensitive) {
                            return null;
                        }

                        const labelIds =
                            element.getAttribute(
                                "aria-labelledby"
                            ) || "";

                        const labelledBy = labelIds
                            .split(/\\s+/)
                            .map(id => document.getElementById(id))
                            .filter(Boolean)
                            .map(node => node.innerText)
                            .join(" ");

                        const labels = element.labels
                            ? Array.from(element.labels)
                                .map(label => label.innerText)
                                .join(" ")
                            : "";

                        const name = (
                            element.getAttribute("aria-label") ||
                            labelledBy ||
                            labels ||
                            element.getAttribute("placeholder") ||
                            element.getAttribute("title") ||
                            element.innerText ||
                            ""
                        ).trim().slice(0, 250);

                        return {
                            tag: tag,
                            role:
                                element.getAttribute("role") || "",
                            name: name,
                            type: type,
                            placeholder:
                                element.getAttribute(
                                    "placeholder"
                                ) || "",
                            href:
                                element.getAttribute("href") || "",
                            editable:
                                element.isContentEditable ||
                                tag === "textarea" ||
                                (
                                    tag === "input" &&
                                    [
                                        "",
                                        "text",
                                        "search",
                                        "email",
                                        "url",
                                        "tel",
                                        "number"
                                    ].includes(type)
                                )
                        };
                    }
                """)

                if info is None:

                    continue

                element_id = uuid.uuid4().hex[:12]

                self.elements[element_id] = {
                    "handle": handle,
                    "info": info
                }

                discovered.append({
                    "element_id": element_id,
                    **info
                })

                if len(discovered) >= 100:

                    break

            except Exception:

                continue

        return {
            "status": "success",
            "url": self.page.url,
            "title": await self.page.title(),
            "total_elements": len(discovered),
            "elements": discovered
        }

    # ==============================
    # RESOLVE DISCOVERED ELEMENT
    # ==============================

    async def resolve_element(self, element_id):

        if self.page.url != self.discovery_url:

            self.elements.clear()

            raise RuntimeError(
                "Page changed. Discover elements again."
            )

        element = self.elements.get(element_id)

        if element is None:

            raise RuntimeError(
                "Unknown or expired element ID."
            )

        handle = element["handle"]

        connected = await handle.evaluate(
            "element => element.isConnected"
        )

        if not connected:

            raise RuntimeError(
                "Element changed. Discover elements again."
            )

        if not await handle.is_visible():

            raise RuntimeError(
                "Element is no longer visible."
            )

        if not await handle.is_enabled():

            raise RuntimeError(
                "Element is disabled."
            )

        return element

    # ==============================
    # CLICK DISCOVERED ELEMENT
    # ==============================

    async def click_discovered_element(
        self,
        element_id: str
    ):

        try:

            element = await self.resolve_element(
                element_id
            )

            handle = element["handle"]

            await handle.click(timeout=10000)

            return {
                "status": "success",
                "action": "click",
                "element": element["info"]["name"],
                "url": self.page.url
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }

        finally:

            self.elements.clear()

    # ==============================
    # FILL DISCOVERED ELEMENT
    # ==============================

    async def fill_discovered_element(
        self,
        element_id: str,
        text: str
    ):

        try:

            element = await self.resolve_element(
                element_id
            )

            handle = element["handle"]

            if not element["info"]["editable"]:

                raise RuntimeError(
                    "Element is not editable."
                )

            sensitive = await handle.evaluate("""
                element => {
                    const type = element.type || "";
                    const autocomplete =
                        element.autocomplete || "";

                    return type === "password" ||
                        /password|one-time-code|cc-/i.test(
                            autocomplete
                        );
                }
            """)

            if sensitive:

                raise RuntimeError(
                    "Sensitive fields are restricted."
                )

            await handle.fill(
                text,
                timeout=10000
            )

            actual = await handle.evaluate("""
                element => element.isContentEditable
                    ? element.innerText
                    : element.value
            """)

            verified = actual == text

            return {
                "status": (
                    "success"
                    if verified
                    else "verification_failed"
                ),
                "action": "fill",
                "element": element["info"]["name"],
                "verified": verified
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }

        finally:

            self.elements.clear()

    # ==============================
    # PRESS KEY ON DISCOVERED ELEMENT
    # ==============================

    async def press_element_key(
        self,
        element_id: str,
        key: str
    ):

        allowed_keys = {
            "Enter",
            "Escape",
            "ArrowDown",
            "ArrowUp",
            "Tab"
        }

        if key not in allowed_keys:

            return {
                "status": "blocked",
                "message": "Key is not permitted."
            }

        try:

            element = await self.resolve_element(
                element_id
            )

            await element["handle"].press(key)

            return {
                "status": "success",
                "action": "press_key",
                "key": key,
                "url": self.page.url
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }

        finally:

            self.elements.clear()

    # ==============================
    # INSPECT PAGE
    # ==============================

    async def inspect_page(self):

        return {
            "status": "success",
            "url": self.page.url,
            "title": await self.page.title(),
            "content": (
                await self.get_page_text()
            )[:10000]
        }

    # ==============================
    # INSPECT MEDIA PLAYBACK
    # ==============================

    async def inspect_media(self):

        if self.page is None:

            return {
                "status": "error",
                "message": "No active webpage."
            }

        async def get_media_state():

            return await self.page.locator(
                "video, audio"
            ).evaluate_all("""
                elements => elements.map(element => ({

                    type: element.tagName.toLowerCase(),

                    paused: element.paused,

                    ended: element.ended,

                    current_time: element.currentTime,

                    duration: Number.isFinite(element.duration)
                        ? element.duration
                        : null,

                    muted: element.muted,

                    volume: element.volume,

                    ready_state: element.readyState

                }))
            """)

        print("[Media] Waiting for playback initialization...")

        media = []

        for attempt in range(15):

            media = await get_media_state()

            if any(
                item["ready_state"] >= 2
                and not item["paused"]
                and not item["ended"]
                for item in media
            ):

                break

            await asyncio.sleep(1)

        first_state = await get_media_state()

        first_url = self.page.url

        await asyncio.sleep(2)

        second_state = await get_media_state()

        playback_verified = False

        if (
            self.page.url == first_url
            and len(first_state) == 1
            and len(second_state) == 1
        ):

            before = first_state[0]

            after = second_state[0]

            playback_verified = (
                not after["paused"]
                and not after["ended"]
                and after["ready_state"] >= 2
                and after["current_time"] >
                    before["current_time"] + 0.5
            )

        print("[Media] Playback verified:", playback_verified)

        return {
            "status": "success",
            "url": self.page.url,
            "title": await self.page.title(),
            "playback_verified": playback_verified,
            "media": second_state
        }

    # ==============================
    # EXISTING BROWSER METHODS
    # ==============================

    async def type_text(self, selector: str, text: str):

        await self.page.locator(selector).fill(text)

        self.elements.clear()

        return "Text entered successfully."

    async def click_element(self, selector: str):

        await self.page.locator(selector).click()

        self.elements.clear()

        return "Element clicked successfully."

    async def press_key(self, selector: str, key: str):

        await self.page.locator(selector).press(key)

        self.elements.clear()

        return "Key pressed successfully."

    async def get_page_text(self):

        return await self.page.locator(
            "body"
        ).inner_text()

    async def take_screenshot(
        self,
        filename="browser_screenshot.png"
    ):

        await self.page.screenshot(
            path=filename,
            full_page=True
        )

        return f"Screenshot saved as {filename}"

    # ==============================
    # HUMAN VERIFICATION
    # ==============================

    async def check_human_verification(self):

        page_text = (
            await self.get_page_text()
        ).lower()

        indicators = [
            "verify you are human",
            "unusual traffic",
            "complete the captcha",
            "security verification",
            "robot or human"
        ]

        return any(
            indicator in page_text
            for indicator in indicators
        )

    async def wait_for_human_verification(self):

        if await self.check_human_verification():

            print("\nHuman verification detected!")

            print(
                "Please complete verification in Brave."
            )

            await asyncio.to_thread(
                input,
                "Press Enter after completing verification..."
            )

        return "Verification check completed."

    # ==============================
    # CLOSE BROWSER
    # ==============================

    async def close(self):

        self.elements.clear()

        try:

            if self.playwright:

                await self.playwright.stop()

        finally:

            self.browser = None

            self.playwright = None

            self.page = None

            self.context = None

            self.discovery_url = None

        print("Charlie disconnected from Brave.")

        print("Your Brave browser remains open.")
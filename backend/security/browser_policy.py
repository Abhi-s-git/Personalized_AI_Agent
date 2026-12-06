import re
import asyncio
import socket
import ipaddress

from urllib.parse import urlparse, urljoin


class BrowserPolicy:

    def __init__(self):

        self.read_only_tools = {
            "read_page",
            "discover_page_elements",
            "inspect_media_state"
        }

        print("Generalized browser policy initialized!")

    def deny(self, reason):

        print("[Browser Policy] Denied:", reason)

        return False

    async def is_public_destination(self, url):

        try:

            parsed = urlparse(url)

            if (
                parsed.scheme != "https"
                or not parsed.hostname
                or parsed.username
                or parsed.password
                or parsed.port not in (None, 443)
            ):
                return False

            addresses = await asyncio.wait_for(
                asyncio.to_thread(
                    socket.getaddrinfo,
                    parsed.hostname,
                    443,
                    type=socket.SOCK_STREAM
                ),
                timeout=5
            )

            return bool(addresses) and all(
                ipaddress.ip_address(
                    address[4][0]
                ).is_global
                for address in addresses
            )

        except Exception:

            return False

    async def can_auto_authorize(
        self,
        tool_name,
        arguments,
        browser,
        command
    ):

        if tool_name in self.read_only_tools:

            return True

        # General website navigation

        if tool_name == "open_website":

            url = arguments.get("url", "")

            parsed = urlparse(url)

            if not await self.is_public_destination(url):
                return self.deny("Invalid destination.")

            # Allow explicitly requested URLs or matching
            # website homepages.

            normalized_command = re.sub(
                r"[^a-z0-9]", "", command.lower()
            )

            labels = (parsed.hostname or "").split(".")

            requested = any(
                len(label) >= 4
                and label.lower() in normalized_command
                for label in labels
                if label not in ("www", "https")
            )

            if url in command:
                return True

            return (
                requested
                and parsed.path in ("", "/")
                and not parsed.query
                and not parsed.fragment
            )

        # Internet searches

        # General internet searches

        if tool_name == "open_website":

            url = arguments.get("url", "")

            if not await self.is_public_destination(url):

                return self.deny(
                    "Invalid public HTTPS destination."
                )

            print(
                "[Browser Policy] Navigation authorized:",
                url,
                flush=True
            )

            return True


        if browser.page is None:

            return self.deny("No active webpage.")

        if not await self.is_public_destination(
            browser.page.url
        ):
            return self.deny("Invalid current destination.")

        if await browser.check_human_verification():

            return self.deny(
                "Human verification required."
            )

        try:

            element = await browser.resolve_element(
                arguments.get("element_id", "")
            )

            handle = element["handle"]

            info = await handle.evaluate("""
                element => ({
                    tag: element.tagName.toLowerCase(),
                    role: element.getAttribute("role") || "",
                    name: (
                        element.getAttribute("aria-label") ||
                        element.getAttribute("placeholder") ||
                        element.getAttribute("title") ||
                        element.innerText ||
                        ""
                    ).trim(),
                    type: element.type || "",
                    inputName: element.name || "",
                    value: element.value || "",
                    href: element.getAttribute("href") || "",
                    target: element.getAttribute("target") || "",
                    autocomplete: element.autocomplete || "",
                    download: element.hasAttribute("download"),
                    hasForm: Boolean(element.form),
                    searchForm: Boolean(
                        element.closest('[role="search"]')
                    )
                })
            """)

            name = info["name"].lower()

            # Protect sensitive fields.

            if (
                info["type"] in (
                    "password", "hidden", "file"
                )
                or re.search(
                    r"password|one-time-code|cc-",
                    info["autocomplete"],
                    re.IGNORECASE
                )
            ):

                return self.deny("Sensitive field.")

            is_search_input = (
                info["tag"] == "input"
                and info["type"] in ("text", "search")
                and (
                    info["type"] == "search"
                    or info["role"] == "searchbox"
                    or info["searchForm"]
                    or "search" in name
                    or info["inputName"] in (
                        "q", "query", "search", "search_query"
                    )
                )
            )

            # Enter ordinary search queries.

            if tool_name == "fill_page_element":

                text = arguments.get("text", "")

                if not is_search_input:

                    return self.deny(
                        "Element is not a recognized search field."
                    )

                if (
                    not isinstance(text, str)
                    or not text.strip()
                    or len(text) > 500
                    or any(ord(char) < 32 for char in text)
                ):

                    return self.deny("Invalid search text.")

                print(
                    "[Browser Policy] Search input authorized:",
                    text,
                    flush=True
                )

                return True
            # Submit a search.

            if tool_name == "press_page_key":

                if (
                    is_search_input
                    and arguments.get("key") == "Enter"
                    and bool(info["value"].strip())
                ):

                    print(
                        "[Browser Policy] Search submission authorized.",
                        flush=True
                    )

                    return True

                return self.deny(
                    "Unsupported keyboard interaction."
                )
            # General link navigation.

            if tool_name == "click_page_element":

                if (
                    info["tag"] == "a"
                    and info["href"]
                    and not info["download"]
                    and info["target"] in ("", "_self")
                ):

                    destination = urljoin(
                        browser.page.url,
                        info["href"]
                    )

                    parsed = urlparse(destination)

                    current = urlparse(browser.page.url)

                    if re.search(
                        r"logout|signout|delete|remove|checkout|"
                        r"purchase|payment|unsubscribe|authorize",
                        destination,
                        re.IGNORECASE
                    ):
                        return self.deny(
                            "Potentially consequential link."
                        )

                    return (
                        parsed.hostname == current.hostname
                        and await self.is_public_destination(
                            destination
                        )
                    )

                # Allow a search button associated with
                # a single visible, requested search field.

                if (
                    info["tag"] == "button"
                    and name == "search"
                ):

                    fields = browser.page.locator(
                        'input[type="search"], '
                        'input[role="searchbox"], '
                        'input[name="q"], '
                        'input[name="search_query"]'
                    )

                    visible_fields = []

                    for field in await fields.all():

                        if await field.is_visible():
                            visible_fields.append(field)

                    if len(visible_fields) != 1:
                        return self.deny(
                            "Search field is ambiguous."
                        )

                    query = await visible_fields[0].input_value()

                    return bool(query.strip())

                return self.deny(
                    f"Unverified button action: {name}"
                )

            return self.deny(
                f"Unsupported tool: {tool_name}"
            )

        except Exception as error:

            return self.deny(str(error))
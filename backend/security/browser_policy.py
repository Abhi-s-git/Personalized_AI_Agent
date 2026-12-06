import re
from urllib.parse import urlparse, urljoin


class BrowserPolicy:

    def __init__(self):

        self.read_only_tools = {
            "read_page",
            "discover_page_elements",
            "inspect_media_state"
        }

        self.media_domains = {
            "youtube.com",
            "www.youtube.com"
        }

        print("Browser policy initialized!")

    def deny(self, reason):

        print("[Browser Policy] Denied:", reason)

        return False

    def is_public_url(self, url):

        try:

            parsed = urlparse(url)

            return (
                parsed.scheme == "https"
                and bool(parsed.hostname)
                and not parsed.username
                and not parsed.password
                and parsed.port in (None, 443)
            )

        except (ValueError, TypeError):

            return False

    def is_media_url(self, url):

        return (
            self.is_public_url(url)
            and urlparse(url).hostname in self.media_domains
        )

    def valid_query(self, query, command):

        return (
            isinstance(query, str)
            and bool(query.strip())
            and len(query) <= 200
            and query.lower().strip() in command
        )

    async def can_auto_authorize(
        self,
        tool_name,
        arguments,
        browser,
        command
    ):

        command = command.lower().strip()

        if tool_name in self.read_only_tools:

            return True

        # Website navigation

        if tool_name == "open_website":

            url = arguments.get("url", "")

            if not self.is_media_url(url):

                return self.deny("Unsupported destination.")

            parsed = urlparse(url)

            return (
                "youtube" in command
                and parsed.path in ("", "/")
                and not parsed.query
            )

        # Public internet search

        if tool_name == "search_web":

            return self.valid_query(
                arguments.get("query", ""),
                command
            )

        if browser.page is None:

            return self.deny("No active webpage.")

        if not self.is_media_url(browser.page.url):

            return self.deny("Unsupported website.")

        if "youtube" not in command:

            return self.deny("Website not requested.")

        if not any(
            word in command
            for word in ("play", "watch", "search")
        ):

            return self.deny("Unsupported task.")

        if await browser.check_human_verification():

            return self.deny("Human verification required.")

        try:

            element = await browser.resolve_element(
                arguments.get("element_id", "")
            )

            handle = element["handle"]

            info = await handle.evaluate("""
                element => ({
                    tag: element.tagName.toLowerCase(),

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

                    download: element.hasAttribute("download"),

                    autocomplete:
                        element.getAttribute("autocomplete") || "",

                    id: element.id || ""
                })
            """)

            name = info["name"].lower()

            if (
                info["type"] == "password"
                or re.search(
                    r"password|one-time-code|cc-",
                    info["autocomplete"],
                    re.IGNORECASE
                )
            ):

                return self.deny("Sensitive input field.")

            is_search_input = (
                info["tag"] == "input"
                and info["inputName"] == "search_query"
                and info["type"] in ("text", "search")
            )

            # Enter search text

            if tool_name == "fill_page_element":

                return (
                    is_search_input
                    and self.valid_query(
                        arguments.get("text", ""),
                        command
                    )
                )

            # Submit search using Enter

            if tool_name == "press_page_key":

                return (
                    is_search_input
                    and arguments.get("key") == "Enter"
                    and self.valid_query(
                        info["value"],
                        command
                    )
                )

            if tool_name == "click_page_element":

                # Allow the YouTube search button only
                # when the current query matches the command.

                if (
                    info["tag"] == "button"
                    and name == "search"
                ):

                    search_input = browser.page.locator(
                        'input[name="search_query"]'
                    )

                    if await search_input.count() != 1:

                        return self.deny(
                            "Search input is ambiguous."
                        )

                    if not await search_input.is_visible():

                        return self.deny(
                            "Search input is not visible."
                        )

                    query = await search_input.input_value()

                    return self.valid_query(
                        query,
                        command
                    )

                # Open discovered video links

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

                    return (
                        self.is_media_url(destination)
                        and urlparse(destination).path == "/watch"
                    )

                return self.deny(
                    f"Unsupported click target: {name}"
                )

            return self.deny(
                f"Unsupported tool: {tool_name}"
            )

        except Exception as error:

            return self.deny(str(error))
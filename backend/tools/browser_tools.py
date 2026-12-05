from urllib.parse import quote_plus


def register_browser_tools(registry, browser):
    """
    Register browser capabilities with Charlie's Tool Registry.
    """

    async def open_website(url: str):
        return await browser.open_website(url)

    async def search_web(query: str):
        """Search the web using Brave Search."""

        search_url = (
            "https://search.brave.com/search?q="
            + quote_plus(query)
        )

        result = await browser.open_website(search_url)

        return {
            "status": "success",
            "search_query": query,
            "url": result["url"],
            "title": result["title"]
        }

    async def read_page():
        """Read the currently open webpage."""

        content = await browser.get_page_text()

        return content[:10000]

    async def take_screenshot():
        """Capture the current browser page."""

        return await browser.take_screenshot(
            "charlie_screenshot.png"
        )

    # Tool 1: Open website
    registry.register(
        name="open_website",
        description="Open a website using Brave Browser.",
        parameters={
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The website URL to open."
                }
            },
            "required": ["url"]
        },
        handler=open_website
    )

    # Tool 2: Search the web
    registry.register(
        name="search_web",
        description="Search the internet using Brave Search.",
        parameters={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query."
                }
            },
            "required": ["query"]
        },
        handler=search_web
    )

    # Tool 3: Read webpage
    registry.register(
        name="read_page",
        description="Read text from the currently open webpage.",
        parameters={
            "type": "object",
            "properties": {},
            "required": []
        },
        handler=read_page
    )

    # Tool 4: Take screenshot
    registry.register(
        name="take_screenshot",
        description="Take a screenshot of the current webpage.",
        parameters={
            "type": "object",
            "properties": {},
            "required": []
        },
        handler=take_screenshot
    )
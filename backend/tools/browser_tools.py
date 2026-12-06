from urllib.parse import quote_plus

from security.permissions import PermissionLevel


def register_browser_tools(registry, browser):

    async def open_website(url: str):

        return await browser.open_website(url)

    async def search_web(query: str):

        search_url = (
            "https://search.brave.com/search?q="
            + quote_plus(query)
        )

        result = await browser.open_website(
            search_url
        )

        return {
            "status": "success",
            "search_query": query,
            "url": result["url"],
            "title": result["title"]
        }

    async def read_page():

        return await browser.inspect_page()

    async def take_screenshot():

        return await browser.take_screenshot(
            "charlie_screenshot.png"
        )

    def register(
        name,
        description,
        handler,
        properties=None,
        required=None,
        permission=PermissionLevel.ALLOWED
    ):

        registry.register(
            name=name,
            description=description,
            parameters={
                "type": "object",
                "properties": properties or {},
                "required": required or []
            },
            handler=handler,
            permission=permission
        )

    register(
        name="open_website",
        description="Open a website in Brave.",
        handler=open_website,
        properties={
            "url": {"type": "string"}
        },
        required=["url"],
        permission=PermissionLevel.CONFIRMATION_REQUIRED
    )

    register(
        name="search_web",
        description="Search the internet using Brave.",
        handler=search_web,
        properties={
            "query": {"type": "string"}
        },
        required=["query"],
        permission=PermissionLevel.CONFIRMATION_REQUIRED
    )

    register(
        name="read_page",
        description="Inspect current webpage content.",
        handler=read_page
    )

    register(
        name="discover_page_elements",
        description=(
            "Discover visible webpage controls and their "
            "temporary element IDs. Rediscover after actions."
        ),
        handler=browser.discover_elements
    )

    register(
        name="click_page_element",
        description=(
            "Click an element using its discovered ID. "
            "Never invent element IDs."
        ),
        handler=browser.click_discovered_element,
        properties={
            "element_id": {"type": "string"}
        },
        required=["element_id"],
        permission=PermissionLevel.CONFIRMATION_REQUIRED
    )

    register(
        name="fill_page_element",
        description=(
            "Enter text into a discovered editable element."
        ),
        handler=browser.fill_discovered_element,
        properties={
            "element_id": {"type": "string"},
            "text": {"type": "string"}
        },
        required=["element_id", "text"],
        permission=PermissionLevel.CONFIRMATION_REQUIRED
    )

    register(
        name="press_page_key",
        description=(
            "Press a permitted key on a discovered element."
        ),
        handler=browser.press_element_key,
        properties={
            "element_id": {"type": "string"},
            "key": {"type": "string"}
        },
        required=["element_id", "key"],
        permission=PermissionLevel.CONFIRMATION_REQUIRED
    )

    register(
        name="inspect_media_state",
        description=(
            "Inspect video and audio playback state "
            "on the current webpage."
        ),
        handler=browser.inspect_media
    )

    register(
        name="take_screenshot",
        description="Capture the current webpage.",
        handler=take_screenshot,
        permission=PermissionLevel.CONFIRMATION_REQUIRED
    )
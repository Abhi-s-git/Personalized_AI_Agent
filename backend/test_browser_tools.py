import asyncio

from automation.browser_controller import BrowserController
from tools.registry import ToolRegistry
from tools.browser_tools import register_browser_tools


async def main():

    browser = BrowserController()
    registry = ToolRegistry()

    try:
        # Start Brave
        await browser.start()

        # Register browser capabilities
        register_browser_tools(registry, browser)

        print("\nCharlie's Available Tools:")
        print(registry.list_tools())

        # Ask registry to execute Brave Search
        print("\nSearching Brave...")

        result = await registry.execute(
            "search_web",
            {"query": "Latest developments in Agentic AI"}
        )

        print("\nSearch Result:")
        print(result)

        # Read search results
        print("\nReading webpage...")

        content = await registry.execute(
            "read_page",
            {}
        )

        print(content[:2000])

        input("\nPress Enter to close Brave...")

    finally:
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
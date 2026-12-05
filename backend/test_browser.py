import asyncio

from automation.browser_controller import BrowserController


async def main():

    charlie_browser = BrowserController()

    try:
        await charlie_browser.start()

        # Open Google
        await charlie_browser.open_website(
            "https://www.brave.com"
        )

        print("\n brave opened successfully!")

        # Enter search query
        await charlie_browser.type_text(
            "#searchbox",
            "Python automation tutorials"
        )

        print("Search text entered!")

        # Press Enter
        await charlie_browser.press_key(
            "#searchbox",
            "Enter"
        )

        await charlie_browser.page.wait_for_load_state(
            "domcontentloaded"
        )
        await charlie_browser.wait_for_human_verification()

        print("\nSearch completed!")

        # Read webpage title
        print("Page title:", await charlie_browser.page.title())

        # Read webpage content
        page_text = await charlie_browser.get_page_text()

        print("\nFirst 1000 characters of webpage:")
        print(page_text[:1000])

        # Take screenshot
        result = await charlie_browser.take_screenshot()

        print("\n", result)

        input("\nPress Enter to close the browser...")

    finally:
        await charlie_browser.close()


if __name__ == "__main__":
    asyncio.run(main())
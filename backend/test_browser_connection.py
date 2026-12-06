import asyncio

from automation.browser_controller import BrowserController


async def main():

    browser = BrowserController()

    try:

        await browser.start()

        browser.browser.on(
            "disconnected",
            lambda _: print("[EVENT] Browser disconnected!")
        )

        browser.page.on(
            "close",
            lambda _: print("[EVENT] Page closed!")
        )

        browser.page.on(
            "crash",
            lambda _: print("[EVENT] Page crashed!")
        )

        browser.page.context.on(
            "close",
            lambda _: print("[EVENT] Browser context closed!")
        )

        print("\nOpening YouTube...")

        result = await browser.open_website(
            "https://www.youtube.com"
        )

        print(result)

        for i in range(10):

            print(f"\n--- Connection check {i + 1} ---")

            connected = browser.browser.is_connected()

            page_closed = browser.page.is_closed()

            print("Browser connected:", connected)
            print("Page closed:", page_closed)

            if not connected or page_closed:

                print("Browser connection lost.")
                break

            print("Current URL:", browser.page.url)

            try:

                count = await browser.page.locator(
                    "button, input, a[href]"
                ).count()

                print("Interactive elements:", count)

            except Exception as error:

                print("DOM inspection error:", error)
                break

            await asyncio.sleep(2)

        print("\nConnection test completed.")

    except Exception as error:

        print("Error:", error)

    finally:

        await browser.close()


if __name__ == "__main__":

    asyncio.run(main())
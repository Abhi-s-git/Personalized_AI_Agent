import asyncio

from automation.browser_controller import BrowserController


async def main():

    browser = BrowserController()

    try:

        await browser.start()

        print("\nOpening YouTube...")

        result = await browser.open_website(
            "https://www.youtube.com"
        )

        print(result)

        await asyncio.to_thread(
            input,
            "\nWait until YouTube loads, then press Enter..."
        )

        while True:

            print("\n================================")
            print("      DISCOVERED ELEMENTS")
            print("================================")

            result = await browser.discover_elements()

            print("Page:", result["title"])
            print("Total elements:", result["total_elements"])

            for element in result["elements"]:

                print(
                    f"\nID: {element['element_id']}"
                )

                print(
                    "Tag:", element["tag"],
                    "| Role:", element["role"]
                )

                print("Name:", element["name"])
                print("Editable:", element["editable"])

            print("\n================================")
            print("1. Click element")
            print("2. Fill element")
            print("3. Press Enter on element")
            print("4. Inspect media")
            print("5. Refresh discovery")
            print("6. Exit")
            print("================================")

            choice = await asyncio.to_thread(
                input,
                "\nChoose action: "
            )

            choice = choice.strip()

            if choice == "6":

                break

            if choice == "5":

                continue

            if choice == "4":

                print(await browser.inspect_media())

                continue

            if choice not in ("1", "2", "3"):

                print("Invalid choice.")

                continue

            element_id = await asyncio.to_thread(
                input,
                "Enter element ID: "
            )

            element_id = element_id.strip()

            if choice == "1":

                result = (
                    await browser.click_discovered_element(
                        element_id
                    )
                )

            elif choice == "2":

                text = await asyncio.to_thread(
                    input,
                    "Enter text: "
                )

                result = (
                    await browser.fill_discovered_element(
                        element_id,
                        text
                    )
                )

            else:

                result = await browser.press_element_key(
                    element_id,
                    "Enter"
                )

            print("\nAction result:", result)

            await asyncio.to_thread(
                input,
                "\nPress Enter to discover updated elements..."
            )

    finally:

        await browser.close()


if __name__ == "__main__":

    try:

        asyncio.run(main())

    except KeyboardInterrupt:

        print("\nCharlie stopped.")
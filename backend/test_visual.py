import asyncio
import pygetwindow as gw

from automation.visual_controller import VisualController


async def main():

    visual = VisualController()

    while True:

        element = await asyncio.to_thread(
            input,
            "\nWhich element should Charlie click? "
        )

        if element.lower().strip() == "exit":
            break

        print("\nSwitch to the target application.")
        print("Capturing the window in 8 seconds...")

        await asyncio.sleep(2)

        window = gw.getActiveWindow()

        if window is None:

            print("No active window found.")
            continue

        print("\nTarget window:", window.title)

        result = await visual.click_element_by_description(
            element,
            window.title
        )

        print("\nExecution result:")
        print(result)


if __name__ == "__main__":

    asyncio.run(main())
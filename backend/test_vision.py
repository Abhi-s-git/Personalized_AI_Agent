import asyncio

from ai.vision import CharlieVision
from automation.screen_controller import ScreenController


async def main():

    screen = ScreenController()

    vision = CharlieVision()

    print("\nOpen the application you want Charlie to analyze.")

    print("Capturing the active window in 10 seconds...")

    await asyncio.sleep(10)

    screenshot = screen.capture_active_window()

    print("\nScreenshot result:")

    print(screenshot)

    if screenshot["status"] != "success":

        print("Screenshot capture failed.")

        return

    print("\nAnalyzing screenshot...")

    analysis = await vision.analyze_screen(

        screenshot["path"],

        """
        Identify the application displayed in this screenshot.

        Describe its interface.

        List the visible buttons, menus, search bars
        and other interactive elements.
        """
    )

    print("\nVision analysis:")

    print(analysis)

    while True:

        element = await asyncio.to_thread(
            input,
            "\nWhich UI element should Charlie locate? "
        )

        if element.lower().strip() == "exit":

            break

        result = await vision.locate_element(

            screenshot["path"],

            element
        )

        print("\nElement detection result:")

        print(result)

        if (
            result["status"] == "success"
            and result.get("found")
        ):

            x = screenshot["offset_x"] + round(
                result["x"] / 1000
                * (screenshot["width"] - 1)
            )

            y = screenshot["offset_y"] + round(
                result["y"] / 1000
                * (screenshot["height"] - 1)
            )

            print("\nActual screen coordinates:")

            print({
                "x": x,
                "y": y
            })


if __name__ == "__main__":

    asyncio.run(main())
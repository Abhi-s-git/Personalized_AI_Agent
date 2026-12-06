import asyncio
import pygetwindow as gw

from pathlib import Path

from ai.vision import CharlieVision
from automation.screen_controller import ScreenController
from automation.mouse_controller import MouseController


class VisualController:

    def __init__(self):

        self.screen = ScreenController()
        self.vision = CharlieVision()
        self.mouse = MouseController()

        print("Visual controller initialized!")

    async def click_element_by_description(
        self,
        element: str,
        expected_window: str
    ):

        screenshot = None

        try:

            # Verify the active window
            window = gw.getActiveWindow()

            if window is None:
                raise RuntimeError("No active window found.")

            if window.title != expected_window:
                raise RuntimeError("Incorrect active window.")

            original_window = window

            original_bounds = (
                window.left,
                window.top,
                window.right,
                window.bottom
            )

            # Capture a fresh screenshot
            screenshot = self.screen.capture_active_window()

            if screenshot["status"] != "success":
                return screenshot

            if screenshot["window"] != expected_window:
                raise RuntimeError("Target window changed.")

            print("\nAnalyzing screenshot...")
            print("Looking for:", element)

            # Locate the requested element
            result = await self.vision.locate_element(
                screenshot["path"],
                element
            )

            if result["status"] != "success":
                return result

            if not result.get("found"):

                return {
                    "status": "error",
                    "message": "Element not found or ambiguous.",
                    "details": result.get("description")
                }

            # Convert normalized coordinates
            x = screenshot["offset_x"] + round(
                result["x"] / 1000
                * (screenshot["width"] - 1)
            )

            y = screenshot["offset_y"] + round(
                result["y"] / 1000
                * (screenshot["height"] - 1)
            )

            print("\nElement detected:", element)
            print("Screen coordinates:", x, y)

            # Verify that the window has not changed
            current_window = gw.getActiveWindow()

            if (
                current_window is None
                or current_window != original_window
                or current_window.title != expected_window
            ):
                raise RuntimeError(
                    "Active window changed during analysis."
                )

            current_bounds = (
                current_window.left,
                current_window.top,
                current_window.right,
                current_window.bottom
            )

            if current_bounds != original_bounds:
                raise RuntimeError(
                    "Window moved or resized during analysis."
                )

            # Move the cursor to the detected element
            move_result = self.mouse.move_mouse(x, y)

            if move_result["status"] != "success":
                return move_result

            # Ask for confirmation during testing
            # Allow the cursor to settle before clicking
            print("\nClicking detected element in 2 seconds...")

            await asyncio.sleep(2)



            current_window = gw.getActiveWindow()

            if (
                current_window is None
                or current_window != original_window
                or current_window.title != expected_window
            ):
                raise RuntimeError("Incorrect target window.")

            current_bounds = (
                current_window.left,
                current_window.top,
                current_window.right,
                current_window.bottom
            )

            if current_bounds != original_bounds:
                raise RuntimeError("Target window position changed.")

            # Perform the click
            click_result = self.mouse.click(
                x,
                y,
                expected_window
            )
            print("Mouse click result:", click_result)
            if click_result["status"] != "success":
                return click_result

            await asyncio.sleep(1)

            return {
                "status": "success",
                "element": element,
                "x": x,
                "y": y,
                "description": result.get("description"),
                "message": "Click performed. Verify the result."
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }

        finally:

            # Remove temporary screenshot
            if screenshot and screenshot.get("path"):

                try:
                    Path(screenshot["path"]).unlink(
                        missing_ok=True
                    )
                except OSError:
                    pass
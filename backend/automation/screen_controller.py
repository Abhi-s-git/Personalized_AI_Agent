from pathlib import Path
from datetime import datetime

import pyautogui
import pygetwindow as gw


class ScreenController:

    def __init__(self):

        self.screenshot_dir = (
            Path(__file__).resolve().parent.parent
            / "screenshots"
        )

        self.screenshot_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        print("Screen controller initialized!")

    def capture_screen(self):

        try:

            screenshot = pyautogui.screenshot()

            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S_%f"
            )

            path = self.screenshot_dir / (
                f"desktop_{timestamp}.png"
            )

            screenshot.save(path)

            return {
                "status": "success",
                "path": str(path),
                "width": screenshot.width,
                "height": screenshot.height
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }

    def capture_active_window(self):

        try:

            window = gw.getActiveWindow()

            if window is None:
                raise RuntimeError("No active window found.")

            screenshot = pyautogui.screenshot()

            left = max(0, window.left)
            top = max(0, window.top)

            right = min(
                screenshot.width,
                window.right
            )

            bottom = min(
                screenshot.height,
                window.bottom
            )

            if right <= left or bottom <= top:
                raise RuntimeError(
                    "Window is outside the captured screen."
                )

            screenshot = screenshot.crop(
                (left, top, right, bottom)
            )

            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S_%f"
            )

            path = self.screenshot_dir / (
                f"window_{timestamp}.png"
            )

            screenshot.save(path)

            return {
                "status": "success",
                "window": window.title,
                "path": str(path),
                "width": screenshot.width,
                "height": screenshot.height,
                "offset_x": left,
                "offset_y": top
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }
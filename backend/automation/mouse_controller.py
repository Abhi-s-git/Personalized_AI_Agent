import pyautogui
import pygetwindow as gw


class MouseController:

    def __init__(self):

        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.2

        print("Mouse controller initialized!")

    def get_screen_size(self):

        width, height = pyautogui.size()

        return {
            "width": width,
            "height": height
        }

    def get_mouse_position(self):

        x, y = pyautogui.position()

        return {
            "x": x,
            "y": y
        }

    def validate_coordinates(self, x, y):

        if not pyautogui.onScreen(x, y):
            raise ValueError("Coordinates are outside the screen.")

    def check_target(self, expected_window, x, y):

        window = gw.getActiveWindow()

        if window is None:
            raise RuntimeError("No active window found.")

        if window.title != expected_window:
            raise RuntimeError("Incorrect active window.")

        if not (
            window.left <= x < window.right
            and window.top <= y < window.bottom
        ):
            raise RuntimeError(
                "Coordinates are outside the target window."
            )

    def move_mouse(self, x: int, y: int):

        try:

            self.validate_coordinates(x, y)

            pyautogui.moveTo(x, y, duration=0.5)

            return {
                "status": "success",
                "x": x,
                "y": y
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }

    def click(self, x: int, y: int, expected_window: str):

        try:

            self.validate_coordinates(x, y)

            self.check_target(expected_window, x, y)

            pyautogui.click(x, y)

            return {
                "status": "success",
                "action": "click",
                "x": x,
                "y": y
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }

    def double_click(
        self, x: int, y: int, expected_window: str
    ):

        try:

            self.validate_coordinates(x, y)

            self.check_target(expected_window, x, y)

            pyautogui.doubleClick(x, y, interval=0.15)

            return {
                "status": "success",
                "action": "double_click",
                "x": x,
                "y": y
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }

    def right_click(
        self, x: int, y: int, expected_window: str
    ):

        try:

            self.validate_coordinates(x, y)

            self.check_target(expected_window, x, y)

            pyautogui.rightClick(x, y)

            return {
                "status": "success",
                "action": "right_click",
                "x": x,
                "y": y
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }

    def scroll(self, amount: int, expected_window: str):

        try:

            x, y = pyautogui.position()

            self.check_target(expected_window, x, y)

            if not -20 <= amount <= 20:
                raise ValueError("Scroll amount exceeds limit.")

            pyautogui.scroll(amount)

            return {
                "status": "success",
                "action": "scroll",
                "amount": amount
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }
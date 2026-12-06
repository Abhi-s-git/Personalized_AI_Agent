import time
import pyautogui
import pyperclip
import pygetwindow as gw


class KeyboardController:

    def __init__(self):

        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.2

        print("Keyboard controller initialized!")

    def check_target(self, expected_window):

        window = gw.getActiveWindow()

        if window is None:
            raise RuntimeError("No active window found.")

        if window.title != expected_window:
            raise RuntimeError(
                f"Incorrect active window: {window.title}"
            )

        return window.title

    def type_text(self, text: str, expected_window: str):

        try:

            self.check_target(expected_window)

            previous_clipboard = pyperclip.paste()

            try:

                pyperclip.copy(text)

                self.check_target(expected_window)

                pyautogui.hotkey("ctrl", "v")

                time.sleep(0.5)

            finally:

                pyperclip.copy(previous_clipboard)

            return {
                "status": "success",
                "action": "paste_text",
                "window": expected_window,
                "characters": len(text)
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }

    def press_key(self, key: str, expected_window: str):

        key = key.lower().strip()

        allowed_keys = [
            "up", "down", "left", "right",
            "home", "end", "pageup", "pagedown"
        ]

        if key not in allowed_keys:

            return {
                "status": "error",
                "message": "Unsupported keyboard key."
            }

        try:

            self.check_target(expected_window)

            pyautogui.press(key)

            return {
                "status": "success",
                "key": key
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }

    def shortcut(self, keys: list, expected_window: str):

        keys = [key.lower().strip() for key in keys]

        allowed_shortcuts = [
            ["ctrl", "a"],
            ["ctrl", "c"],
            ["ctrl", "f"]
        ]

        if keys not in allowed_shortcuts:

            return {
                "status": "error",
                "message": "Unsupported keyboard shortcut."
            }

        try:

            self.check_target(expected_window)

            pyautogui.hotkey(*keys)

            return {
                "status": "success",
                "shortcut": keys
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }
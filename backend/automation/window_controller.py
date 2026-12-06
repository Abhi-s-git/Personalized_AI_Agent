import pygetwindow as gw


class WindowController:

    def __init__(self):

        print("Window controller initialized!")

    def list_windows(self):

        return [
            window.title
            for window in gw.getAllWindows()
            if window.title.strip() and window.visible
        ]

    def get_active_window(self):

        window = gw.getActiveWindow()

        if window is None:

            return {
                "status": "error",
                "message": "No active window found."
            }

        return {
            "status": "success",
            "window": window.title
        }

    def find_window(self, title):

        query = title.lower().strip()

        if not query:
            return None

        windows = [
            window
            for window in gw.getAllWindows()
            if window.title.strip() and window.visible
        ]

        exact_matches = [
            window for window in windows
            if window.title.lower() == query
        ]

        matches = exact_matches or [
            window for window in windows
            if query in window.title.lower()
        ]

        if not matches:
            return None

        if len(matches) > 1:

            return {
                "status": "confirmation_required",
                "matches": [
                    window.title for window in matches
                ]
            }

        return matches[0]

    def manage_window(self, title, action):

        window = self.find_window(title)

        if window is None:

            return {
                "status": "error",
                "message": f"Window '{title}' not found."
            }

        if isinstance(window, dict):
            return window

        try:

            if action == "activate":

                if window.isMinimized:
                    window.restore()

                window.activate()

            elif action == "minimize":

                window.minimize()

            elif action == "maximize":

                window.maximize()

            elif action == "restore":

                window.restore()

            else:

                return {
                    "status": "error",
                    "message": "Unsupported window action."
                }

            return {
                "status": "success",
                "window": window.title,
                "action": action
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }
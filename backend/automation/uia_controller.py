from pywinauto import Desktop
from pywinauto.uia_defines import NoPatternInterfaceError

class UIAController:
    def find_control(
        self,
        title,
        control_name,
        control_type=None
    ):

        window = self.find_window(title)

        controls = window.descendants()

        matches = []
        seen = set()

        query = control_name.lower().strip()

        if not query:
            raise ValueError("Control name cannot be empty.")

        for control in controls:

            info = control.element_info

            name = (info.name or "").lower()
            automation_id = (info.automation_id or "").lower()

            if control_type and info.control_type != control_type:
                continue

            if query != name and query != automation_id:
                continue

            if not control.is_enabled():
                continue

            try:
                runtime_id = tuple(
                    info.element.GetRuntimeId()
                )
            except Exception:
                runtime_id = None

            if runtime_id:

                if runtime_id in seen:
                    continue

                seen.add(runtime_id)

            matches.append(control)

        print("Unique matching controls:", len(matches))

        if not matches:
            raise RuntimeError("Control not found.")

        if len(matches) > 1:
            raise RuntimeError("Multiple distinct matching controls.")

        return matches[0]
    def interact_control(
        self,
        title,
        control_name,
        control_type=None
    ):

        try:

            control = self.find_control(
                title,
                control_name,
                control_type
            )

            if not control.is_enabled():
                raise RuntimeError("Control is disabled.")

            actual_type = control.element_info.control_type

            # Check whether InvokePattern is supported.

            try:

                invoke_pattern = control.iface_invoke

            except NoPatternInterfaceError:

                invoke_pattern = None

            if invoke_pattern is not None:

                invoke_pattern.Invoke()

                return {
                    "status": "success",
                    "window": title,
                    "control": control_name,
                    "control_type": actual_type,
                    "method": "InvokePattern"
                }

            # Check whether SelectionItemPattern is supported.

            try:

                selection_pattern = control.iface_selection_item

            except NoPatternInterfaceError:

                selection_pattern = None

            if selection_pattern is not None:

                selection_pattern.Select()

                return {
                    "status": "success",
                    "window": title,
                    "control": control_name,
                    "control_type": actual_type,
                    "method": "SelectionItemPattern"
                }

            return {
                "status": "unsupported",
                "message": (
                    "Control does not support "
                    "direct invocation or selection."
                )
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }
    def set_text(
        self,
        title,
        control_name,
        text
    ):

        try:

            control = self.find_control(
                title,
                control_name,
                control_type="Edit"
            )

            if not control.is_enabled():
                raise RuntimeError("Control is disabled.")

            if control.element_info.element.CurrentIsPassword:
                raise RuntimeError("Password fields are restricted.")

            value_pattern = control.iface_value

            if value_pattern.CurrentIsReadOnly:
                raise RuntimeError("Control is read-only.")

            value_pattern.SetValue(text)

            actual_value = value_pattern.CurrentValue

            return {
                "status": (
                    "success"
                    if actual_value == text
                    else "verification_failed"
                ),
                "window": title,
                "control": control_name,
                "characters": len(text),
                "verified": actual_value == text,
                "method": "UI Automation ValuePattern"
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }

    def get_text(self, title, control_name):

        try:

            control = self.find_control(
                title,
                control_name,
                control_type="Edit"
            )

            if control.element_info.element.CurrentIsPassword:
                raise RuntimeError("Password fields are restricted.")

            value = control.iface_value.CurrentValue

            return {
                "status": "success",
                "window": title,
                "control": control_name,
                "value": value
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }
    def __init__(self):

        self.desktop = Desktop(backend="uia")

        print("UI Automation controller initialized!")

    def list_windows(self):

        try:

            windows = []

            for window in self.desktop.windows():

                title = window.window_text()

                if title.strip():

                    windows.append({
                        "title": title,
                        "handle": window.handle,
                        "process_id": window.process_id()
                    })

            return {
                "status": "success",
                "windows": windows
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }

    def find_window(self, title):

        query = title.lower().strip()

        if not query:
            raise ValueError("Window title cannot be empty.")

        windows = self.desktop.windows()

        exact_matches = [
            window for window in windows
            if window.window_text().lower() == query
        ]

        matches = exact_matches or [
            window for window in windows
            if query in window.window_text().lower()
        ]

        if not matches:
            raise RuntimeError("Window not found.")

        if len(matches) > 1:
            raise RuntimeError(
                "Multiple matching windows: "
                + str([
                    window.window_text()
                    for window in matches
                ])
            )

        return matches[0]

    def inspect_controls(self, title):

        try:

            window = self.find_window(title)

            controls = []

            for control in window.descendants():

                info = control.element_info

                controls.append({
                    "name": info.name,
                    "control_type": info.control_type,
                    "automation_id": info.automation_id,
                    "enabled": control.is_enabled()
                })

            return {
                "status": "success",
                "window": window.window_text(),
                "controls": controls
            }
            if not controls:
                return {
                    "status": "unavailable",
                    "window": window.window_text(),
                    "message": (
            "No accessible UI controls were discovered. "
            "The application may be minimized or its "
            "interface may be temporarily unavailable."
        )
    }
        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }

    def invoke_button(self, title, button_name):

        try:

            window = self.find_window(title)

            matches = [
                control
                for control in window.descendants(
                    control_type="Button"
                )
                if control.element_info.name.lower()
                == button_name.lower().strip()
            ]

            if not matches:
                raise RuntimeError("Button not found.")

            if len(matches) > 1:
                raise RuntimeError("Multiple matching buttons.")

            button = matches[0]

            if not button.is_enabled():
                raise RuntimeError("Button is disabled.")

            # Direct UI Automation invocation
            button.iface_invoke.Invoke()

            return {
                "status": "success",
                "window": window.window_text(),
                "button": button_name,
                "method": "UI Automation Invoke"
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }
        
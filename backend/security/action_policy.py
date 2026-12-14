from security.permissions import PermissionLevel


class ActionPolicy:

    def __init__(self):

        self.read_only_tools = {
            "discover_windows",
            "discover_controls",
            "list_windows",
            "list_applications",
            "get_active_window",

            # Browser observation tools
            "read_page",
            "discover_page_elements",
            "inspect_media_state"
        }

        # Routine desktop operations
        self.automatic_tools = {
            "open_application",
            "refresh_applications"
        }

        self.blocked_tools = {
            "execute_shell_command",
            "modify_registry",
            "disable_security",
            "access_credentials"
        }

        self.sensitive_tools = {
            "send_message",
            "send_email",
            "delete_file",
            "make_payment",
            "submit_form"
        }

        self.generic_action_tools = {
            "interact_control",
            "set_control_text",
            "read_control_text",
            "type_text",
            "keyboard_shortcut",
            "press_key",

            # Browser interaction tools
            "open_website",
            "search_web",
            "click_page_element",
            "fill_page_element",
            "press_page_key",
            "take_screenshot"
        }

        print("Action policy initialized!")

    def evaluate(self, tool_name, arguments):

        if tool_name in self.blocked_tools:
            return PermissionLevel.BLOCKED

        if tool_name in self.sensitive_tools:
            return PermissionLevel.CONFIRMATION_REQUIRED

        if tool_name in self.read_only_tools:
            return PermissionLevel.ALLOWED

        if tool_name in self.automatic_tools:
            return PermissionLevel.ALLOWED

        if tool_name in self.generic_action_tools:
            return PermissionLevel.CONFIRMATION_REQUIRED

        return PermissionLevel.BLOCKED
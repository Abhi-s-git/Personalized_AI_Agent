from enum import Enum


class PermissionLevel(str, Enum):

    ALLOWED = "allowed"
    CONFIRMATION_REQUIRED = "confirmation_required"
    BLOCKED = "blocked"


class PermissionManager:

    def __init__(self):

        self.tool_permissions = {}

        print("Permission manager initialized!")

    def register_permission(self, tool_name, permission):

        self.tool_permissions[tool_name] = PermissionLevel(
            permission
        )

    def check_permission(self, tool_name):

        permission = self.tool_permissions.get(
            tool_name,
            PermissionLevel.BLOCKED
        )

        return {
            "tool": tool_name,
            "permission": permission.value,
            "allowed": permission == PermissionLevel.ALLOWED
        }

    def list_permissions(self):

        return {
            name: permission.value
            for name, permission
            in self.tool_permissions.items()
        }
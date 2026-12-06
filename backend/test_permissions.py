from security.permissions import (
    PermissionManager,
    PermissionLevel
)


permissions = PermissionManager()


permissions.register_permission(
    "discover_windows",
    PermissionLevel.ALLOWED
)

permissions.register_permission(
    "discover_controls",
    PermissionLevel.ALLOWED
)

permissions.register_permission(
    "set_control_text",
    PermissionLevel.CONFIRMATION_REQUIRED
)

permissions.register_permission(
    "interact_control",
    PermissionLevel.CONFIRMATION_REQUIRED
)

permissions.register_permission(
    "send_message",
    PermissionLevel.CONFIRMATION_REQUIRED
)

permissions.register_permission(
    "execute_shell_command",
    PermissionLevel.BLOCKED
)


print("\nRegistered permissions:")

for tool, permission in permissions.list_permissions().items():

    print(f"{tool}: {permission}")


print("\nTesting permissions:\n")


test_tools = [

    "discover_windows",
    "discover_controls",
    "set_control_text",
    "interact_control",
    "send_message",
    "execute_shell_command",
    "unknown_tool"

]


for tool in test_tools:

    print(permissions.check_permission(tool))
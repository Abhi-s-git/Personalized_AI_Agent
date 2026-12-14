from security.permissions import PermissionLevel


def register_desktop_tools(registry, desktop):

    registry.register(
        name="open_application",

        description=(
            "Finds and launches a Windows application "
            "registered on the user's computer. "
            "Accepts any application name. "
            "If multiple matches are returned, ask the "
            "user which application they intended."
        ),

        parameters={
            "type": "OBJECT",
            "properties": {
                "application": {
                    "type": "STRING",
                    "description": (
                        "Name of the application to launch."
                    )
                }
            },
            "required": ["application"]
        },

        handler=desktop.open_application,

        permission=PermissionLevel.ALLOWED
    )

    registry.register(
        name="list_applications",

        description=(
            "Returns the names of discovered "
            "Windows applications."
        ),

        parameters={
            "type": "OBJECT",
            "properties": {}
        },

        handler=desktop.list_applications,

        permission=PermissionLevel.ALLOWED
    )

    registry.register(
        name="refresh_applications",

        description=(
            "Refreshes the list of discovered Windows "
            "applications after installation or removal."
        ),

        parameters={
            "type": "OBJECT",
            "properties": {}
        },

        handler=desktop.refresh_applications,

        permission=PermissionLevel.ALLOWED
    )
from security.permissions import PermissionLevel


def register_uia_tools(registry, uia):

    registry.register(
        name="discover_windows",

        description=(
            "Discover currently open Windows applications "
            "using Windows UI Automation."
        ),

        parameters={
            "type": "object",
            "properties": {}
        },

        handler=uia.list_windows,

        permission=PermissionLevel.ALLOWED
    )

    registry.register(
        name="discover_controls",

        description=(
            "Discover available UI controls in an application "
            "including buttons, text fields and list items."
        ),

        parameters={
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "Application window title"
                }
            },
            "required": ["title"]
        },

        handler=uia.inspect_controls,

        permission=PermissionLevel.ALLOWED
    )

    registry.register(
        name="set_control_text",

        description=(
            "Set the value of a discovered application text "
            "field directly through Windows UI Automation "
            "without physical keyboard input."
        ),

        parameters={
            "type": "object",
            "properties": {
                "title": {
                    "type": "string"
                },
                "control_name": {
                    "type": "string",
                    "description": "Control name or automation ID"
                },
                "text": {
                    "type": "string"
                }
            },
            "required": [
                "title",
                "control_name",
                "text"
            ]
        },

        handler=uia.set_text,

        permission=PermissionLevel.CONFIRMATION_REQUIRED
    )

    registry.register(
        name="read_control_text",

        description=(
            "Read the current value of a discovered "
            "application text field."
        ),

        parameters={
            "type": "object",
            "properties": {
                "title": {
                    "type": "string"
                },
                "control_name": {
                    "type": "string"
                }
            },
            "required": [
                "title",
                "control_name"
            ]
        },

        handler=uia.get_text,

        permission=PermissionLevel.CONFIRMATION_REQUIRED
    )

    registry.register(
        name="interact_control",

        description=(
            "Invoke or select a discovered application control "
            "through Windows UI Automation without moving "
            "the physical mouse."
        ),

        parameters={
            "type": "object",
            "properties": {
                "title": {
                    "type": "string"
                },
                "control_name": {
                    "type": "string"
                },
                "control_type": {
                    "type": "string",
                    "description": "Optional UI control type"
                }
            },
            "required": [
                "title",
                "control_name"
            ]
        },

        handler=uia.interact_control,

        permission=PermissionLevel.CONFIRMATION_REQUIRED
    )
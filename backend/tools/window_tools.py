def register_window_tools(registry, controller):

    registry.register(
        name="list_windows",

        description=(
            "Lists all currently visible Windows desktop windows "
            "and their actual window titles. Use this tool to "
            "identify the correct window before managing it."
        ),

        parameters={
            "type": "OBJECT",
            "properties": {}
        },

        handler=controller.list_windows
    )

    registry.register(
        name="get_active_window",

        description=(
            "Identifies the currently active foreground window."
        ),

        parameters={
            "type": "OBJECT",
            "properties": {}
        },

        handler=controller.get_active_window
    )

    registry.register(
        name="manage_window",

        description=(
            "Activates, minimizes, maximizes or restores "
            "an existing desktop window. Use its actual "
            "window title obtained from list_windows "
            "or get_active_window."
        ),

        parameters={
            "type": "OBJECT",

            "properties": {

                "title": {
                    "type": "STRING",
                    "description": "Actual title of the target window."
                },

                "action": {
                    "type": "STRING",
                    "enum": [
                        "activate",
                        "minimize",
                        "maximize",
                        "restore"
                    ]
                }
            },

            "required": ["title", "action"]
        },

        handler=controller.manage_window
    )
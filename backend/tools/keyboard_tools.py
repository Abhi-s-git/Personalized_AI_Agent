def register_keyboard_tools(registry, keyboard):

    registry.register(
        name="type_text",

        description=(
            "Types or pastes text into the active desktop window. "
            "Use this to write documents, notes, paragraphs or code. "
            "Verify the active window before calling this tool."
        ),

        parameters={
            "type": "OBJECT",
            "properties": {
                "text": {
                    "type": "STRING",
                    "description": "Complete text to type."
                },
                "expected_window": {
                    "type": "STRING",
                    "description": "Exact title of the active target window."
                }
            },
            "required": ["text", "expected_window"]
        },

        handler=keyboard.type_text
    )

    registry.register(
        name="press_key",

        description=(
            "Presses a supported navigation key "
            "in the active desktop window."
        ),

        parameters={
            "type": "OBJECT",
            "properties": {
                "key": {
                    "type": "STRING",
                    "enum": [
                        "up", "down", "left", "right",
                        "home", "end", "pageup", "pagedown"
                    ]
                },
                "expected_window": {
                    "type": "STRING",
                    "description": "Exact active window title."
                }
            },
            "required": ["key", "expected_window"]
        },

        handler=keyboard.press_key
    )

    registry.register(
        name="keyboard_shortcut",

        description=(
            "Executes a supported keyboard shortcut. "
            "Supported shortcuts are Ctrl+A, Ctrl+C and Ctrl+F."
        ),

        parameters={
            "type": "OBJECT",
            "properties": {
                "keys": {
                    "type": "ARRAY",
                    "items": {
                        "type": "STRING"
                    }
                },
                "expected_window": {
                    "type": "STRING",
                    "description": "Exact active window title."
                }
            },
            "required": ["keys", "expected_window"]
        },

        handler=keyboard.shortcut
    )
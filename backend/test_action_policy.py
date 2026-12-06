from security.action_policy import ActionPolicy


policy = ActionPolicy()


tests = [

    ("discover_windows", {}),

    ("discover_controls", {
        "title": "WhatsApp"
    }),

    ("interact_control", {
        "title": "WhatsApp",
        "control_name": "Akash"
    }),

    ("interact_control", {
        "title": "WhatsApp",
        "control_name": "Send"
    }),

    ("set_control_text", {
        "title": "Brave",
        "text": "Agent Charlie"
    }),

    ("delete_file", {
        "path": "example.txt"
    }),

    ("execute_shell_command", {}),

    ("unknown_tool", {})

]


for tool_name, arguments in tests:

    result = policy.evaluate(
        tool_name,
        arguments
    )

    print("\nTool:", tool_name)
    print("Arguments:", arguments)
    print("Permission:", result.value)
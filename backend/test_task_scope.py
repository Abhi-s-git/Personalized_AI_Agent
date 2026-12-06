from security.task_scope import TaskScopeManager


manager = TaskScopeManager()

allowed_actions = [
    (
        "interact_control",
        {
            "title": "Calculator",
            "control_name": "Five"
        }
    ),
    (
        "interact_control",
        {
            "title": "Calculator",
            "control_name": "Plus"
        }
    )
]

print("\nTEST 1: Create task scope")

task_id = manager.create_scope(
    objective="Perform a calculation",
    allowed_actions=allowed_actions,
    duration=120,
    max_actions=2
)

print("Task ID:", task_id)
print(manager.get_scope())


print("\nTEST 2: Authorized action")

print(
    manager.authorize(
        "interact_control",
        {
            "title": "Calculator",
            "control_name": "Five"
        }
    )
)


print("\nTEST 3: Unauthorized application")

print(
    manager.authorize(
        "interact_control",
        {
            "title": "WhatsApp",
            "control_name": "Send"
        }
    )
)


print("\nTEST 4: Unauthorized tool")

print(
    manager.authorize(
        "execute_shell_command",
        {
            "command": "test"
        }
    )
)


print("\nTEST 5: Remaining authorized action")

print(
    manager.authorize(
        "interact_control",
        {
            "title": "Calculator",
            "control_name": "Plus"
        }
    )
)


print("\nTEST 6: Exceed action limit")

print(
    manager.authorize(
        "interact_control",
        {
            "title": "Calculator",
            "control_name": "Five"
        }
    )
)


print("\nTEST 7: Clear scope")

manager.clear_scope()

print("Active scope:", manager.is_active())
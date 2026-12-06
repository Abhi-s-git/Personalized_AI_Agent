import asyncio

from tools.registry import ToolRegistry
from security.permissions import PermissionLevel


def interact_control(title, control_name):

    print(f"SIMULATED ACTION: {title} -> {control_name}")

    return {
        "status": "success",
        "window": title,
        "control": control_name
    }


def execute_shell_command(command):

    raise RuntimeError(
        "Blocked handler should never execute."
    )


async def main():

    registry = ToolRegistry()

    registry.register(
        name="interact_control",
        description="Simulated control interaction",
        parameters={
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "control_name": {"type": "string"}
            },
            "required": ["title", "control_name"]
        },
        handler=interact_control,
        permission=PermissionLevel.CONFIRMATION_REQUIRED
    )

    registry.register(
        name="execute_shell_command",
        description="Blocked test tool",
        parameters={
            "type": "object",
            "properties": {
                "command": {"type": "string"}
            }
        },
        handler=execute_shell_command,
        permission=PermissionLevel.BLOCKED
    )

    approved_controls = [
        "Five",
        "Plus",
        "Eight",
        "Equals"
    ]

    allowed_actions = [
        (
            "interact_control",
            {
                "title": "Calculator",
                "control_name": control
            }
        )
        for control in approved_controls
    ]

    # Deliberately include a blocked action to verify
    # that task scopes cannot override blocked permissions.

    allowed_actions.append(
        (
            "execute_shell_command",
            {"command": "test"}
        )
    )

    print("\nTEST 1: Create authorized task scope")

    print("Objective: Calculate 5 + 8")
    print("Approved controls:", approved_controls)

    choice = input(
        "Approve simulated task? (yes/no): "
    ).strip().lower()

    if choice != "yes":
        print("Task rejected.")
        return

    registry.task_scope.create_scope(
        objective="Calculate 5 + 8",
        allowed_actions=allowed_actions,
        duration=120,
        max_actions=4
    )

    try:

        print("\nTEST 2: Execute approved controls")

        for control in approved_controls:

            result = await registry.execute(
                "interact_control",
                {
                    "title": "Calculator",
                    "control_name": control
                }
            )

            print(result)

            assert result["status"] == "success"

        print("\nTEST 3: Unauthorized application")

        result = await registry.execute(
            "interact_control",
            {
                "title": "WhatsApp",
                "control_name": "Send"
            }
        )

        print(result)

        assert result["status"] == "confirmation_required"

        registry.reject_request(result["request_id"])

        print("\nTEST 4: Blocked command")

        result = await registry.execute(
            "execute_shell_command",
            {"command": "test"}
        )

        print(result)

        assert result["status"] == "blocked"

        print("\nTEST 5: Exceed authorized action limit")

        result = await registry.execute(
            "interact_control",
            {
                "title": "Calculator",
                "control_name": "Five"
            }
        )

        print(result)

        assert result["status"] == "confirmation_required"

        registry.reject_request(result["request_id"])

    finally:

        registry.task_scope.clear_scope()

    print("\nActive scope:", registry.task_scope.is_active())

    print("\nALL TESTS PASSED")


if __name__ == "__main__":

    asyncio.run(main())
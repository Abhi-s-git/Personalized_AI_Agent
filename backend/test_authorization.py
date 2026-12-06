import asyncio

from tools.registry import ToolRegistry
from security.permissions import PermissionLevel


def discover_windows():

    return {
        "status": "success",
        "windows": ["Calculator", "WhatsApp", "Brave"]
    }


def send_message(recipient, message):

    print("\nSIMULATED MESSAGE HANDLER EXECUTED")

    return {
        "status": "success",
        "recipient": recipient,
        "message": message
    }


def execute_shell_command():

    print("COMMAND HANDLER EXECUTED")

    return {"status": "success"}


async def main():

    registry = ToolRegistry()

    registry.register(
        name="discover_windows",
        description="Discover available windows",
        parameters={
            "type": "object",
            "properties": {}
        },
        handler=discover_windows,
        permission=PermissionLevel.ALLOWED
    )

    registry.register(
        name="send_message",
        description="Simulate sending a message",
        parameters={
            "type": "object",
            "properties": {
                "recipient": {"type": "string"},
                "message": {"type": "string"}
            },
            "required": ["recipient", "message"]
        },
        handler=send_message,
        permission=PermissionLevel.CONFIRMATION_REQUIRED
    )

    registry.register(
        name="execute_shell_command",
        description="Simulated system command",
        parameters={
            "type": "object",
            "properties": {}
        },
        handler=execute_shell_command,
        permission=PermissionLevel.BLOCKED
    )

    print("\nTEST 1: Autonomous action")

    print(
        await registry.execute(
            "discover_windows",
            {}
        )
    )

    print("\nTEST 2: Sensitive action")

    arguments = {
        "recipient": "Test Contact",
        "message": "Hello from Charlie"
    }

    result = await registry.execute(
        "send_message",
        arguments
    )

    print(result)

    if result["status"] == "confirmation_required":

        request_id = result["request_id"]

        choice = input(
            "\nApprove this action? (yes/no): "
        ).strip().lower()

        if choice == "yes":

            print(
                registry.approve_request(request_id)
            )

            result = await registry.execute(
                "send_message",
                arguments,
                approval_id=request_id
            )

            print(result)

            print("\nTEST 3: Reuse approval")

            print(
                await registry.execute(
                    "send_message",
                    arguments,
                    approval_id=request_id
                )
            )

        else:

            print(
                registry.reject_request(request_id)
            )

    print("\nTEST 4: Blocked action")

    print(
        await registry.execute(
            "execute_shell_command",
            {}
        )
    )


if __name__ == "__main__":

    asyncio.run(main())
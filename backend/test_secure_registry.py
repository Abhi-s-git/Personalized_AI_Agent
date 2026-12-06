import asyncio

from tools.registry import ToolRegistry
from security.permissions import PermissionLevel


def greet_user():

    return {
        "status": "success",
        "message": "Hello! I am Charlie."
    }


def send_message():

    print("MESSAGE HANDLER EXECUTED")

    return {
        "status": "success"
    }


def execute_command():

    print("COMMAND HANDLER EXECUTED")

    return {
        "status": "success"
    }


async def main():

    registry = ToolRegistry()

    registry.register(
        name="greet_user",
        description="Greet the user",
        parameters={
            "type": "object",
            "properties": {}
        },
        handler=greet_user,
        permission=PermissionLevel.ALLOWED
    )

    registry.register(
        name="send_message",
        description="Simulated message sending",
        parameters={
            "type": "object",
            "properties": {}
        },
        handler=send_message,
        permission=PermissionLevel.CONFIRMATION_REQUIRED
    )

    registry.register(
        name="execute_command",
        description="Simulated system command",
        parameters={
            "type": "object",
            "properties": {}
        },
        handler=execute_command,
        permission=PermissionLevel.BLOCKED
    )

    print("\nRegistered tools:")

    print(registry.list_tools())

    print("\nRegistered permissions:")

    print(registry.list_permissions())

    print("\nTEST 1: Allowed tool")

    print(
        await registry.execute("greet_user", {})
    )

    print("\nTEST 2: Confirmation required")

    print(
        await registry.execute("send_message", {})
    )

    print("\nTEST 3: Blocked tool")

    print(
        await registry.execute("execute_command", {})
    )

    print("\nTEST 4: Unknown tool")

    print(
        await registry.execute("unknown_tool", {})
    )


if __name__ == "__main__":

    asyncio.run(main())
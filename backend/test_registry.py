import asyncio

from tools.registry import ToolRegistry


def greet_user(name: str):
    return f"Hello {name}! I'm Charlie."


async def main():

    registry = ToolRegistry()

    # Register a sample tool
    registry.register(
        name="greet_user",
        description="Greet a user by name.",
        parameters={
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Name of the user."
                }
            },
            "required": ["name"]
        },
        handler=greet_user
    )

    # Display registered tools
    print("\nAvailable tools:")
    print(registry.list_tools())

    # Display tool definitions
    print("\nTool definitions:")
    print(registry.get_tool_definitions())

    # Execute the tool
    print("\nExecuting tool:")

    result = await registry.execute(
        "greet_user",
        {"name": "Abhi"}
    )

    print(result)


if __name__ == "__main__":
    asyncio.run(main())
import inspect


class ToolRegistry:

    def __init__(self):
        self.tools = {}

    def register(self, name, description, parameters, handler):
        """Register a new tool."""

        if name in self.tools:
            raise ValueError(f"Tool '{name}' already exists.")

        if not callable(handler):
            raise TypeError("Tool handler must be callable.")

        self.tools[name] = {
            "name": name,
            "description": description,
            "parameters": parameters,
            "handler": handler
        }

        print(f"Tool registered: {name}")

    def get_tool_definitions(self):
        """Return tool descriptions without exposing handlers."""

        return [
            {
                "name": tool["name"],
                "description": tool["description"],
                "parameters": tool["parameters"]
            }
            for tool in self.tools.values()
        ]

    async def execute(self, name, arguments):
        """Execute a registered tool."""

        if name not in self.tools:
            raise ValueError(f"Unknown tool: {name}")

        if not isinstance(arguments, dict):
            raise TypeError("Tool arguments must be a dictionary.")

        handler = self.tools[name]["handler"]

        if inspect.iscoroutinefunction(handler):
            return await handler(**arguments)

        return handler(**arguments)

    def list_tools(self):
        """Return names of registered tools."""

        return list(self.tools.keys())
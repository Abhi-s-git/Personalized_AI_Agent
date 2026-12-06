import asyncio

from ai.agent import CharlieAgent

from tools.registry import ToolRegistry
from tools.uia_tools import register_uia_tools

from automation.uia_controller import UIAController


async def main():

    print("\nInitializing Charlie UI Automation Agent...")

    registry = ToolRegistry()

    uia = UIAController()

    # Restrict this initial AI test to Calculator.
    # Do not expose private application controls yet.

    def calculator_windows():

        result = uia.list_windows()

        if result["status"] == "success":

            result["windows"] = [
                window
                for window in result["windows"]
                if window["title"].strip().lower() == "calculator"
            ]

        return result

    class CalculatorTestScope:

        def validate(self, title):

            if title.strip().lower() != "calculator":

                raise PermissionError(
                    "This test only permits Calculator."
                )

        def list_windows(self):

            return calculator_windows()

        def inspect_controls(self, title):

            self.validate(title)

            return uia.inspect_controls(title)

        def set_text(self, title, control_name, text):

            self.validate(title)

            return uia.set_text(
                title,
                control_name,
                text
            )

        def get_text(self, title, control_name):

            self.validate(title)

            return uia.get_text(
                title,
                control_name
            )

        def interact_control(
            self,
            title,
            control_name,
            control_type=None
        ):

            self.validate(title)

            return uia.interact_control(
                title,
                control_name,
                control_type
            )

    register_uia_tools(
        registry,
        CalculatorTestScope()
    )

    agent = CharlieAgent(registry)

    print("\n================================")
    print("     CHARLIE UIA AI AGENT")
    print("================================")

    print("\nAvailable tools:")

    for tool in registry.list_tools():

        print("-", tool)

    print("\nCharlie is ready!")

    while True:

        command = await asyncio.to_thread(
            input,
            "\nYou: "
        )

        command = command.strip()

        if command.lower() in ("exit", "quit"):

            print("Charlie stopped.")

            break

        if not command:

            continue

        try:

            response = await agent.run(command)

            print("\nCharlie:", response)

        except Exception as error:

            print("\nAgent error:", error)


if __name__ == "__main__":

    asyncio.run(main())
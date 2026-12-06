import asyncio

from ai.agent import CharlieAgent
from tools.registry import ToolRegistry
from tools.browser_tools import register_browser_tools
from automation.browser_controller import BrowserController


async def main():

    browser = BrowserController()

    await browser.start()

    try:

        registry = ToolRegistry()

        register_browser_tools(
            registry,
            browser
        )

        agent = CharlieAgent(registry)

        print("\n================================")
        print("      AGENT CHARLIE ONLINE")
        print("================================")

        print("\nAvailable tools:")
        print(registry.list_tools())

        while True:

            try:
                command = await asyncio.to_thread(input, "\nYou: ")
                command = command.strip()

            except (EOFError, KeyboardInterrupt):
                break

            if command.lower() == "exit":
                break

            if not command:
                continue

            try:

                response = await agent.run(command)

                print("\nCharlie:", response)

            except Exception as error:

                print("\nAgent error:", error)

    finally:

        await browser.close()


if __name__ == "__main__":

    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("\nCharlie stopped.")
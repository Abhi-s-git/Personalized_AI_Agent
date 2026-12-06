import asyncio

from automation.browser_controller import BrowserController

from tools.registry import ToolRegistry

from tools.browser_tools import register_browser_tools

from ai.browser_agent import CharlieBrowserAgent


async def main():

    browser = BrowserController()

    try:

        await browser.start()

        registry = ToolRegistry()

        register_browser_tools(
            registry,
            browser
        )

        agent = CharlieBrowserAgent(
            registry
        )

        print("\n================================")
        print("      CHARLIE BROWSER AGENT")
        print("================================")

        print("\nAvailable tools:")

        for tool in registry.list_tools():

            print("-", tool)

        print("\nEnter a browser command.")

        print("Type exit to stop Charlie.")

        while True:

            command = await asyncio.to_thread(
                input,
                "\nYou: "
            )

            command = command.strip()

            if command.lower() in (
                "exit",
                "quit"
            ):

                break

            if not command:

                continue

            print("\nCharlie is thinking...")

            try:

                response = await agent.run(
                    command
                )

                print(
                    "\nCharlie:",
                    response
                )

            except Exception as error:

                print(
                    "\nAgent error:",
                    error
                )

    finally:

        await browser.close()


if __name__ == "__main__":

    try:

        asyncio.run(main())

    except KeyboardInterrupt:

        print("\nCharlie stopped.")
import asyncio

from automation.browser_controller import BrowserController

from tools.registry import ToolRegistry
from tools.browser_tools import register_browser_tools

from ai.browser_agent import CharlieBrowserAgent


class BrowserService:

    def __init__(self):

        self.browser = None

        self.registry = None

        self.agent = None

        self.execution_lock = asyncio.Lock()

        print(
            "[Browser Service] Initialized.",
            flush=True
        )


    # ========================================
    # INITIALIZE BRAVE
    # ========================================

    async def ensure_started(self):

        if (
            self.browser is not None
            and self.browser.browser is not None
            and self.browser.browser.is_connected()
            and self.browser.page is not None
            and not self.browser.page.is_closed()
            and self.agent is not None
        ):

            return

        if self.browser is not None:

            await self.close_connection()

        print(
            "[Browser Service] Connecting to Brave...",
            flush=True
        )

        self.browser = BrowserController()

        try:

            await self.browser.start()

            self.registry = ToolRegistry()

            register_browser_tools(
                self.registry,
                self.browser
            )

            self.agent = CharlieBrowserAgent(
                self.registry
            )

            print(
                "[Browser Service] Ready.",
                flush=True
            )

        except Exception:

            await self.close_connection()

            raise


    # ========================================
    # EXECUTE BROWSER COMMAND
    # ========================================

    async def execute(self, command: str):

        if not command or not command.strip():

            return "No browser command was provided."

        async with self.execution_lock:

            try:

                await self.ensure_started()

                print(
                    f"[Browser Service] Executing: {command}",
                    flush=True
                )

                response = await self.agent.run(
                    command
                )

                print(
                    f"[Browser Service] Result: {response}",
                    flush=True
                )

                return response

            except Exception as error:

                print(
                    "[Browser Service] Error:",
                    error,
                    flush=True
                )

                if "without CDP" in str(error):

                    return (
                        "Brave is already running without "
                        "automation enabled. Please close "
                        "Brave and ask me again."
                    )

                return (
                    "I encountered an error while "
                    "performing the browser task."
                )


    # ========================================
    # CLOSE CONNECTION
    # ========================================

    async def close_connection(self):

        try:

            if self.browser is not None:

                await self.browser.close()

        finally:

            self.browser = None

            self.registry = None

            self.agent = None


    async def shutdown(self):

        async with self.execution_lock:

            await self.close_connection()

        print(
            "[Browser Service] Stopped.",
            flush=True
        )
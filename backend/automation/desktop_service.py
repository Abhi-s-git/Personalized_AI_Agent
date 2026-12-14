import asyncio

from automation.desktop_controller import DesktopController
from automation.uia_controller import UIAController

from tools.registry import ToolRegistry
from tools.desktop_tools import register_desktop_tools
from tools.uia_tools import register_uia_tools

from ai.agent import CharlieAgent


class DesktopService:

    def __init__(self):

        self.desktop = None
        self.uia = None
        self.registry = None
        self.agent = None

        self.execution_lock = asyncio.Lock()

        print(
            "[Desktop Service] Initialized.",
            flush=True
        )

    # ========================================
    # INITIALIZE DESKTOP AUTOMATION
    # ========================================

    async def ensure_started(self):

        if self.agent is not None:
            return

        print(
            "[Desktop Service] Starting...",
            flush=True
        )

        try:

            self.desktop = DesktopController()

            self.uia = UIAController()

            self.registry = ToolRegistry()

            register_desktop_tools(
                self.registry,
                self.desktop
            )

            register_uia_tools(
                self.registry,
                self.uia
            )

            self.agent = CharlieAgent(
                self.registry
            )

            print(
                "[Desktop Service] Ready.",
                flush=True
            )

        except Exception:

            self.desktop = None
            self.uia = None
            self.registry = None
            self.agent = None

            raise

    # ========================================
    # EXECUTE DESKTOP COMMAND
    # ========================================

    async def execute(self, command: str):

        if not command or not command.strip():

            return "No desktop command was provided."

        async with self.execution_lock:

            try:

                await self.ensure_started()

                print(
                    f"[Desktop Service] Executing: {command}",
                    flush=True
                )

                response = await self.agent.run(
                    command
                )

                print(
                    f"[Desktop Service] Result: {response}",
                    flush=True
                )

                return response

            except Exception as error:

                print(
                    "[Desktop Service] Error:",
                    error,
                    flush=True
                )

                return (
                    "I encountered an error while "
                    "performing the desktop task."
                )

    # ========================================
    # SHUTDOWN
    # ========================================

    async def shutdown(self):

        async with self.execution_lock:

            self.agent = None
            self.registry = None
            self.uia = None
            self.desktop = None

            print(
                "[Desktop Service] Stopped.",
                flush=True
            )
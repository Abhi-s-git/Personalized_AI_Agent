import asyncio

from voice.speaker import CharlieSpeaker
from voice.microphone import CharlieMicrophone
from voice.transcriber import CharlieTranscriber

from ai.brain import generate_response
from ai.intent_router import IntentRouter

from automation.browser_service import BrowserService
from automation.desktop_service import DesktopService

class VoiceService:

    def __init__(self):

        self.speaker = CharlieSpeaker()

        self.microphone = CharlieMicrophone()

        self.transcriber = None

        self.router = IntentRouter()

        self.browser_service = BrowserService()

        self.desktop_service = DesktopService()

        self.speech_lock = asyncio.Lock()

        self.microphone_task = None

        self.stopping = False

        self.history = []

        self.previous_intent = None

        self.previous_command = None

        print(
            "[Voice Service] Initialized.",
            flush=True
        )


    # ========================================
    # TEXT TO SPEECH
    # ========================================

    async def speak(self, text: str):

        if not text or not text.strip():

            return

        async with self.speech_lock:

            await asyncio.to_thread(
                self.speaker.speak,
                text
            )


    # ========================================
    # INTELLIGENT COMMAND ROUTING
    # ========================================

    async def process_command(self, command: str):

        print(
            f"[Charlie] Processing: {command}",
            flush=True
        )

        intent = await self.router.classify(
            command=command,
            previous_intent=self.previous_intent,
            previous_command=self.previous_command
        )

        if self.stopping:

            return "Charlie is shutting down."

        # ------------------------------------
        # BROWSER AUTOMATION
        # ------------------------------------

        if intent == "BROWSER":

            await self.speak(
                "Working on your browser task."
            )

            if self.stopping:

                return "Charlie is shutting down."

            response = await self.browser_service.execute(
                command
            )

        # ------------------------------------
        # DESKTOP AUTOMATION
        # ------------------------------------

        elif intent == "DESKTOP":

            await self.speak(
                "On it."
            )

            if self.stopping:

                return "Charlie is shutting down."

            response = await self.desktop_service.execute(
                command
            )

        # ------------------------------------
        # LOCAL FILE OPERATIONS
        # ------------------------------------

        elif intent == "FILE":

            response = (
                "Local file operations are not "
                "connected yet."
            )

        # ------------------------------------
        # CLARIFICATION
        # ------------------------------------

        elif intent == "CLARIFY":

            response = (
                "Could you specify whether you mean "
                "a website or an installed application?"
            )

        # ------------------------------------
        # GENERAL CONVERSATION
        # ------------------------------------

        else:

            response = await generate_response(
                user_message=command,
                history=self.history[-20:]
            )

            self.history.extend([
                {
                    "role": "user",
                    "content": command
                },
                {
                    "role": "assistant",
                    "content": response
                }
            ])

            self.history = self.history[-20:]

        if intent != "CLARIFY":

            self.previous_intent = intent

            self.previous_command = command

        return response


    # ========================================
    # WAKE WORD DETECTED
    # ========================================

    async def on_wake(self):

        if self.stopping:

            return

        print(
            "[Voice Service] Charlie activated!",
            flush=True
        )

        try:

            await self.speak(
                "Yes, how can I help you?"
            )

            await asyncio.sleep(0.3)

            if self.stopping:

                return

            audio = await asyncio.to_thread(
                self.microphone.record_command
            )

            if self.stopping:

                return

            if audio is None:

                await self.speak(
                    "I did not hear your command."
                )

                return

            print(
                "[STT] Transcribing command...",
                flush=True
            )

            command = await asyncio.to_thread(
                self.transcriber.transcribe,
                audio
            )

            if self.stopping:

                return

            if not command:

                await self.speak(
                    "I could not understand your command."
                )

                return

            print(
                f"\nYou: {command}",
                flush=True
            )

            print(
                "[Charlie] Understanding your request...",
                flush=True
            )

            response = await self.process_command(
                command
            )

            if self.stopping:

                return

            print(
                f"\nCharlie: {response}",
                flush=True
            )

            await self.speak(response)

        except Exception as error:

            print(
                "[Voice Service] Error:",
                error,
                flush=True
            )

            if not self.stopping:

                await self.speak(
                    "Something went wrong while "
                    "processing your command."
                )

        finally:

            await asyncio.sleep(0.3)


    # ========================================
    # STARTUP
    # ========================================

    async def startup(self):

        print(
            "[Voice Service] Starting Charlie...",
            flush=True
        )

        await self.speak(
            "Hello! Charlie is starting."
        )

        try:

            print(
                "[Voice Service] Loading Whisper...",
                flush=True
            )

            self.transcriber = await asyncio.to_thread(
                CharlieTranscriber
            )

        except Exception as error:

            print(
                "[STT] Initialization failed:",
                error,
                flush=True
            )

            if not self.stopping:

                await self.speak(
                    "Speech recognition could not be initialized."
                )

            return

        if self.stopping:

            return

        await self.speak(
            "I am ready. Say Hey Charlie to activate me."
        )

        if self.stopping:

            return

        self.microphone_task = asyncio.create_task(
            self.microphone.start(
                self.on_wake
            )
        )


    # ========================================
    # SHUTDOWN
    # ========================================

    async def shutdown(self):

        print(
            "[Voice Service] Shutting down...",
            flush=True
        )

        self.stopping = True

        self.microphone.stop()

        if self.microphone_task is not None:

            self.microphone_task.cancel()

            await asyncio.gather(
                self.microphone_task,
                return_exceptions=True
            )

        await self.browser_service.shutdown()
        await self.desktop_service.shutdown()
        print(
            "[Voice Service] Stopped.",
            flush=True
        )
import json
import queue
import asyncio
import time
import numpy as np
import sounddevice as sd

from pathlib import Path
from vosk import Model, KaldiRecognizer, SetLogLevel

from ai.planner import CharliePlanner
from ai.task_executor import TaskExecutor

from security.plan_validator import PlanValidator
from security.permissions import PermissionLevel

from automation.uia_controller import UIAController
from tools.registry import ToolRegistry

from voice.speaker import CharlieSpeaker
from voice.transcriber import CharlieTranscriber


# ==============================
# CONFIGURATION
# ==============================

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = str(
    BASE_DIR / "models" / "vosk-model-small-en-us-0.15"
)

SAMPLE_RATE = 16000
BLOCK_SIZE = 1600

WAKE_WORD = "hey charlie"

SILENCE_THRESHOLD = 0.008
SILENCE_DURATION = 1.8

COMMAND_TIMEOUT = 30
SPEECH_START_TIMEOUT = 10

audio_queue = queue.Queue(maxsize=200)

listening = True

SetLogLevel(-1)


# ==============================
# INITIALIZE VOICE MODULES
# ==============================

speaker = CharlieSpeaker()
transcriber = CharlieTranscriber()


# ==============================
# MICROPHONE
# ==============================

def audio_callback(indata, frames, time_info, status):

    if listening:

        try:

            audio_queue.put_nowait(bytes(indata))

        except queue.Full:

            pass


def clear_audio_queue():

    while True:

        try:

            audio_queue.get_nowait()

        except queue.Empty:

            break


# ==============================
# TEXT TO SPEECH
# ==============================

async def speak(text):

    global listening

    previous_state = listening

    listening = False

    clear_audio_queue()

    try:

        await asyncio.to_thread(
            speaker.speak,
            text
        )

    finally:

        await asyncio.sleep(0.3)

        clear_audio_queue()

        listening = previous_state


# ==============================
# COMMAND RECORDING
# ==============================

def record_command():

    print("\nListening for your command...")

    audio_chunks = []

    speech_started = False
    silence_time = 0.0

    start_time = time.monotonic()

    while True:

        elapsed = time.monotonic() - start_time

        if elapsed >= COMMAND_TIMEOUT:

            break

        if (
            not speech_started
            and elapsed >= SPEECH_START_TIMEOUT
        ):

            break

        try:

            audio_data = audio_queue.get(
                timeout=0.2
            )

        except queue.Empty:

            continue

        audio = (
            np.frombuffer(
                audio_data,
                dtype=np.int16
            ).astype(np.float32) / 32768.0
        )

        volume = np.sqrt(
            np.mean(audio ** 2)
        )

        audio_chunks.append(audio)

        if volume > SILENCE_THRESHOLD:

            speech_started = True
            silence_time = 0.0

        elif speech_started:

            silence_time += (
                len(audio) / SAMPLE_RATE
            )

            if silence_time >= SILENCE_DURATION:

                print("Speech completed.")

                break

    if not speech_started or not audio_chunks:

        return None

    return np.concatenate(audio_chunks)


# ==============================
# WAKE WORD RECOGNIZER
# ==============================

def create_wake_recognizer(model):

    return KaldiRecognizer(
        model,
        SAMPLE_RATE,
        json.dumps([
            WAKE_WORD,
            "[unk]"
        ])
    )


# ==============================
# AUTONOMOUS TASK ENGINE
# ==============================

class AutonomousVoiceEngine:

    def __init__(self):

        self.planner = CharliePlanner()

        self.validator = PlanValidator()

        self.uia = UIAController()

        self.registry = ToolRegistry()

        self.executor = TaskExecutor(
            self.registry
        )

        self.target_handle = None
        self.target_pid = None

        self.registry.register(
            name="interact_control",

            description=(
                "Interact with a discovered "
                "application control."
            ),

            parameters={
                "type": "object",

                "properties": {
                    "title": {
                        "type": "string"
                    },

                    "control_name": {
                        "type": "string"
                    },

                    "control_type": {
                        "type": "string"
                    }
                },

                "required": [
                    "title",
                    "control_name"
                ]
            },

            handler=self.interact_control,

            permission=(
                PermissionLevel.CONFIRMATION_REQUIRED
            )
        )

        print("Autonomous voice engine initialized!")

    # ------------------------------
    # VERIFY APPLICATION IDENTITY
    # ------------------------------

    def verify_target(self):

        window = self.uia.find_window(
            "Calculator"
        )

        if (
            window.handle != self.target_handle
            or window.process_id() != self.target_pid
        ):

            raise RuntimeError(
                "Target application identity changed."
            )

    # ------------------------------
    # DIRECT APPLICATION INTERACTION
    # ------------------------------

    def interact_control(
        self,
        title,
        control_name,
        control_type=None
    ):

        if title != "Calculator":

            return {
                "status": "blocked",

                "message": (
                    "Application outside "
                    "the current test scope."
                )
            }

        self.verify_target()

        return self.uia.interact_control(
            title,
            control_name,
            control_type
        )

    # ------------------------------
    # PROCESS VOICE COMMAND
    # ------------------------------

    async def run(self, command):

        print("\n[1] Discovering application...")

        try:

            window = self.uia.find_window(
                "Calculator"
            )

            self.target_handle = window.handle

            self.target_pid = window.process_id()

        except Exception:

            return (
                "Calculator is not available. "
                "Please open Calculator first."
            )

        print("\n[2] Discovering application controls...")

        context = self.uia.inspect_controls(
            "Calculator"
        )

        if (
            context.get("status") != "success"
            or not context.get("controls")
        ):

            return (
                "I could not discover the "
                "application controls."
            )

        print(
            "Discovered controls:",
            len(context["controls"])
        )

        # Generate task plan.

        print("\n[3] Generating task plan...")

        result = await self.planner.create_plan(
            command,
            context
        )

        if result.get("status") != "success":

            print(result)

            return "I could not generate a task plan."

        plan = result["plan"]

        print(
            json.dumps(plan, indent=4)
        )

        if plan.get("executable") is not True:

            print(
                "Planner reason:",
                plan.get("reason")
            )

            return (
                "I cannot complete this command "
                "using the currently available tools."
            )

        # Validate the task.

        print("\n[4] Validating task plan...")

        validation = self.validator.validate(
            plan,
            context
        )

        if validation.get("status") != "valid":

            print(validation)

            return (
                "The generated task plan "
                "could not be validated."
            )

        # Request single task approval.

        print("\n================================")
        print("          TASK APPROVAL")
        print("================================")

        print("Objective:", command)

        print("\nProposed actions:")

        for index, (tool, arguments) in enumerate(
            validation["actions"],
            start=1
        ):

            print(f"\nStep {index}: {tool}")

            print(
                json.dumps(
                    arguments,
                    indent=4
                )
            )

        await speak(
            "I have prepared the task plan. "
            "Please approve it in the terminal."
        )

        choice = await asyncio.to_thread(
            input,
            "\nApprove entire task? (yes/no): "
        )

        if choice.strip().lower() != "yes":

            return "Task cancelled."

        # Recheck the application after approval.

        try:

            self.verify_target()

        except Exception:

            return (
                "The target application changed. "
                "I have cancelled the task."
            )

        # Execute approved actions.

        print("\n[5] Executing approved task...")

        execution = await self.executor.execute_plan(
            command,
            validation
        )

        print("\n================================")
        print("       EXECUTION RESULT")
        print("================================")

        print(
            json.dumps(
                execution,
                indent=4
            )
        )

        if execution.get("status") == "success":

            return (
                "I have executed all approved actions. "
                "Please check the application result."
            )

        return (
            "An action failed. "
            "I have stopped executing the task."
        )


# ==============================
# MAIN CHARLIE ASSISTANT
# ==============================

async def start_charlie():

    global listening

    engine = AutonomousVoiceEngine()

    print("\nCharlie's available tools:")

    print(
        engine.registry.list_tools()
    )

    print("\nLoading Vosk wake-word model...")

    wake_model = Model(MODEL_PATH)

    wake_recognizer = create_wake_recognizer(
        wake_model
    )

    print("\n==============================")
    print("       AGENT CHARLIE")
    print("==============================")

    print('\nSay "Hey Charlie" to activate.')

    print("Press Ctrl+C to stop.\n")

    with sd.RawInputStream(
        samplerate=SAMPLE_RATE,
        blocksize=BLOCK_SIZE,
        dtype="int16",
        channels=1,
        callback=audio_callback
    ):

        while True:

            try:

                audio_data = await asyncio.to_thread(
                    audio_queue.get,
                    True,
                    0.5
                )

            except queue.Empty:

                continue

            if wake_recognizer.AcceptWaveform(
                audio_data
            ):

                result = json.loads(
                    wake_recognizer.Result()
                )

                text = result.get(
                    "text",
                    ""
                ).lower()

                if WAKE_WORD not in text:

                    continue

                print("\nCharlie activated!")

                await speak(
                    "Yes, how can I help you?"
                )

                audio = await asyncio.to_thread(
                    record_command
                )

                listening = False

                try:

                    if audio is None:

                        await speak(
                            "I did not hear your command."
                        )

                    else:

                        print(
                            "Transcribing with Whisper..."
                        )

                        command = await asyncio.to_thread(
                            transcriber.transcribe,
                            audio
                        )

                        if not command:

                            await speak(
                                "I could not understand "
                                "your command."
                            )

                        else:

                            print("\nYou:", command)

                            print(
                                "\nCharlie is thinking..."
                            )

                            response = await engine.run(
                                command
                            )

                            print(
                                "\nCharlie:",
                                response
                            )

                            await speak(response)

                except Exception as error:

                    print("Charlie error:", error)

                    await speak(
                        "Something went wrong "
                        "while processing your command."
                    )

                finally:

                    engine.registry.task_scope.clear_scope()

                    wake_recognizer = (
                        create_wake_recognizer(
                            wake_model
                        )
                    )

                    clear_audio_queue()

                    listening = True

                print("\nCharlie is ready again.")

                print('Say "Hey Charlie".\n')


# ==============================
# ENTRY POINT
# ==============================

if __name__ == "__main__":

    try:

        asyncio.run(start_charlie())

    except KeyboardInterrupt:

        print("\nCharlie stopped.")
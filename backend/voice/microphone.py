import asyncio
import json
import queue
import threading
import time
import numpy as np
from pathlib import Path

import sounddevice as sd

from vosk import Model, KaldiRecognizer, SetLogLevel


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "vosk-model-small-en-us-0.15"

SAMPLE_RATE = 16000
BLOCK_SIZE = 1600

WAKE_WORD = "hey charlie"
SILENCE_THRESHOLD = 0.008
SILENCE_DURATION = 1.8

COMMAND_TIMEOUT = 30
SPEECH_START_TIMEOUT = 10
SetLogLevel(-1)


class CharlieMicrophone:

    def __init__(self):

        self.audio_queue = queue.Queue(maxsize=100)

        self.running = False

        self.listening = threading.Event()

        self.model = None
        self.recognizer = None

        print("[Microphone] Initialized.", flush=True)


    def audio_callback(self, indata, frames, time_info, status):

        if not self.listening.is_set():
            return

        try:

            self.audio_queue.put_nowait(bytes(indata))

        except queue.Full:

            pass


    def clear_queue(self):

        while True:

            try:

                self.audio_queue.get_nowait()

            except queue.Empty:

                break


    def create_recognizer(self):

        return KaldiRecognizer(
            self.model,
            SAMPLE_RATE,
            json.dumps([
                WAKE_WORD,
                "[unk]"
            ])
        )


    def get_audio(self):

        try:

            return self.audio_queue.get(timeout=0.5)

        except queue.Empty:

            return None

    # ========================================
    # RECORD VOICE COMMAND
    # ========================================

    def record_command(self):

        self.clear_queue()

        self.listening.set()

        audio_chunks = []

        speech_started = False

        silence_time = 0.0

        start_time = time.monotonic()

        print(
            "[Microphone] Listening for command...",
            flush=True
        )

        try:

            while self.running:

                elapsed = time.monotonic() - start_time

                if elapsed >= COMMAND_TIMEOUT:
                    break

                if (
                    not speech_started
                    and elapsed >= SPEECH_START_TIMEOUT
                ):
                    break

                try:

                    audio_data = self.audio_queue.get(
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

                        print(
                            "[Microphone] Speech completed.",
                            flush=True
                        )

                        break

            if (
                not self.running
                or not speech_started
                or not audio_chunks
            ):
                return None

            return np.concatenate(audio_chunks)

        finally:

            self.listening.clear()

            self.clear_queue()
    async def start(self, on_wake):

        if self.running:
            return

        self.running = True

        try:

            if not MODEL_PATH.exists():

                raise FileNotFoundError(
                    f"Vosk model not found: {MODEL_PATH}"
                )

            print("[Microphone] Loading Vosk model...", flush=True)

            self.model = await asyncio.to_thread(
                Model,
                str(MODEL_PATH)
            )

            self.recognizer = self.create_recognizer()

            if not self.running:
                return

            with sd.RawInputStream(
                samplerate=SAMPLE_RATE,
                blocksize=BLOCK_SIZE,
                dtype="int16",
                channels=1,
                callback=self.audio_callback
            ):

                self.listening.set()

                print(
                    '[Microphone] Listening for "Hey Charlie"...',
                    flush=True
                )

                while self.running:

                    audio_data = await asyncio.to_thread(
                        self.get_audio
                    )

                    if audio_data is None:
                        continue

                    if not self.running:
                        break

                    if self.recognizer.AcceptWaveform(audio_data):

                        result = json.loads(
                            self.recognizer.Result()
                        )

                        text = result.get("text", "").lower()

                        if WAKE_WORD not in text:
                            continue

                        print(
                            "[Microphone] Wake word detected!",
                            flush=True
                        )

                        self.listening.clear()

                        self.clear_queue()

                        try:

                            await on_wake()

                        finally:

                            self.clear_queue()

                            self.recognizer = self.create_recognizer()

                            if self.running:

                                self.listening.set()

                                print(
                                    "[Microphone] Listening again...",
                                    flush=True
                                )

        except asyncio.CancelledError:

            raise

        except Exception as error:

            print("[Microphone] Error:", error, flush=True)

        finally:

            self.running = False

            self.listening.clear()

            self.clear_queue()

            print("[Microphone] Stopped.", flush=True)


    def stop(self):

        self.running = False

        self.listening.clear()

        self.clear_queue()
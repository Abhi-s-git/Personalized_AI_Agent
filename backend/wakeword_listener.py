import json
import queue
import sounddevice as sd
from vosk import Model, KaldiRecognizer

# Configuration
MODEL_PATH = "models/vosk-model-small-en-us-0.15"
SAMPLE_RATE = 16000
WAKE_WORD = "hey charlie"

audio_queue = queue.Queue()


def audio_callback(indata, frames, time, status):
    if status:
        print(status)

    audio_queue.put(bytes(indata))


def start_wake_word_listener():
    print("Loading Charlie's speech recognition model...")

    model = Model(MODEL_PATH)
    recognizer = KaldiRecognizer(model, SAMPLE_RATE)

    print("Charlie is listening...")
    print('Say "Hey Charlie" to activate.')
    print("Press Ctrl+C to stop.\n")

    with sd.RawInputStream(
        samplerate=SAMPLE_RATE,
        blocksize=4000,
        dtype="int16",
        channels=1,
        callback=audio_callback
    ):

        try:
            while True:
                audio_data = audio_queue.get()

                if recognizer.AcceptWaveform(audio_data):
                    result = json.loads(recognizer.Result())
                    recognized_text = result.get("text", "").lower()

                    if recognized_text:
                        print("Heard:", recognized_text)

                    if WAKE_WORD in recognized_text:
                        print("\nCharlie activated!")
                        print("Wake phrase detected: Hey Charlie\n")

                        # Temporary test: stop after detection.
                        break

        except KeyboardInterrupt:
            print("\nCharlie listener stopped.")


if __name__ == "__main__":
    start_wake_word_listener()
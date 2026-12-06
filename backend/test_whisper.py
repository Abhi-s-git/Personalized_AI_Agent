import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

os.environ["HF_HOME"] = str(
    BASE_DIR / "models" / "huggingface"
)

import sounddevice as sd
import numpy as np

from faster_whisper import WhisperModel

SAMPLE_RATE = 16000
DURATION = 8

print("Loading Whisper model...")

model = WhisperModel(
    "small.en",
    device="cpu",
    compute_type="int8",
    download_root=str(BASE_DIR / "models" / "whisper"),
    local_files_only=True
)

print("Whisper loaded successfully!")

while True:

    input("\nPress Enter to start recording...")

    print("Speak now. Recording for 8 seconds...")

    audio = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32"
    )

    sd.wait()

    print("Recording completed.")
    print("Transcribing...")

    audio = np.squeeze(audio)

    segments, info = model.transcribe(
        audio,
        language="en",
        beam_size=5,
        vad_filter=True,
        condition_on_previous_text=False
    )

    transcription = " ".join(
        segment.text.strip()
        for segment in segments
    )

    print("\nYou said:", transcription)
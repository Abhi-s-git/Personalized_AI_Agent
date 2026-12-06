import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

os.environ["HF_HOME"] = str(
    BASE_DIR / "models" / "huggingface"
)

from faster_whisper import WhisperModel


class CharlieTranscriber:

    def __init__(self):

        print("Loading Whisper model...")

        self.model = WhisperModel(
            "small.en",
            device="cpu",
            compute_type="int8",
            download_root=str(
                BASE_DIR / "models" / "whisper"
            ),
            local_files_only=True
        )

        print("Whisper loaded successfully!")

    def transcribe(self, audio):

        segments, info = self.model.transcribe(
            audio,
            language="en",
            beam_size=5,
            vad_filter=True,
            condition_on_previous_text=False
        )

        text = " ".join(
            segment.text.strip()
            for segment in segments
        )

        return text.strip()
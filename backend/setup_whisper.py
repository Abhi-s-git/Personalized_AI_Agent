from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent

os.environ["HF_HOME"] = str(
    BASE_DIR / "models" / "huggingface"
)

from faster_whisper import WhisperModel

MODEL_DIR = BASE_DIR / "models" / "whisper"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

print("Downloading Whisper Small English model...")
print("Download location:", MODEL_DIR)

model = WhisperModel(
    "small.en",
    device="cpu",
    compute_type="int8",
    download_root=str(MODEL_DIR)
)

print("\nWhisper model loaded successfully!")
print("Charlie is ready to use Whisper.")
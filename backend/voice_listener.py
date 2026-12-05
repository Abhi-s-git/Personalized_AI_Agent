import sounddevice as sd
import numpy as np
import wave

SAMPLE_RATE = 16000
DURATION = 5
CHANNELS = 1

print("\nCharlie is preparing the microphone...")

try:
    print("\nSpeak something when recording starts!")

    audio = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="int16"
    )

    sd.wait()

    # Save microphone recording
    with wave.open("charlie_test.wav", "wb") as file:
        file.setnchannels(CHANNELS)
        file.setsampwidth(2)
        file.setframerate(SAMPLE_RATE)
        file.writeframes(audio.tobytes())

    # Calculate audio volume
    volume = np.sqrt(np.mean(audio.astype(np.float32) ** 2))

    print("\nRecording completed!")
    print(f"Audio volume: {volume:.2f}")
    print("Recording saved as charlie_test.wav")

    if volume < 100:
        print("Warning: Very low audio input. Check your microphone.")
    else:
        print("Microphone is capturing audio successfully!")

except Exception as error:
    print("Microphone error:", error)
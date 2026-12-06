import pythoncom
import win32com.client
import re


class CharlieSpeaker:

    def speak(self, text: str):

        if not text or not text.strip():
            print("[TTS] Empty response received.")
            return

        text = re.sub(r"[*#`]", "", text)

        pythoncom.CoInitialize()

        engine = None

        try:

            print("[TTS] Initializing speech engine...")

            engine = win32com.client.Dispatch(
                "SAPI.SpVoice"
            )

            engine.Rate = 0
            engine.Volume = 100

            print("[TTS] Speaking...", flush=True)

            engine.Speak(text, 0)

            print("[TTS] Speech completed.", flush=True)

        except Exception as error:

            print("[TTS] Error:", error)

        finally:

            engine = None

            pythoncom.CoUninitialize()
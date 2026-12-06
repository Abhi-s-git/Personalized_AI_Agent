import time
import subprocess
import pygetwindow as gw

from automation.keyboard_controller import KeyboardController


keyboard = KeyboardController()

print("\nOpening Notepad...")

subprocess.Popen(["notepad.exe"])

print("Click inside Notepad within 8 seconds.")

time.sleep(8)

window = gw.getActiveWindow()

if window is None or "notepad" not in window.title.lower():

    print("Notepad is not active. Test cancelled.")

else:

    print("Target window:", window.title)

    text = """Hello! I am Agent Charlie.

I am your personal autonomous AI assistant.

My current capabilities include:

1. Voice recognition
2. Browser automation
3. Desktop application discovery
4. Window management
5. Keyboard automation

Here is a sample Python program:

def greet():
    print("Hello from Agent Charlie!")

greet()
"""

    result = keyboard.type_text(
        text,
        expected_window=window.title
    )

    print(result)

    print("\nKeyboard automation test completed.")
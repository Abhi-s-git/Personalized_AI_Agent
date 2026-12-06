import time
import pygetwindow as gw

from automation.mouse_controller import MouseController


mouse = MouseController()

print("\nScreen size:")
print(mouse.get_screen_size())

print("\nMove your mouse to any position.")
print("Recording position in 5 seconds...")

time.sleep(5)

position = mouse.get_mouse_position()

print("\nRecorded position:", position)

print("\nMoving mouse to the center of the screen...")

time.sleep(2)

screen = mouse.get_screen_size()

result = mouse.move_mouse(
    screen["width"] // 2,
    screen["height"] // 2
)

print(result)

time.sleep(2)

print("\nMoving mouse back to the recorded position...")

print(
    mouse.move_mouse(
        position["x"],
        position["y"]
    )
)

print("\nOpen a blank Notepad document.")
print("Place your mouse inside its editing area.")
print("You have 10 seconds.")

time.sleep(10)

window = gw.getActiveWindow()

if window and "notepad" in window.title.lower():

    position = mouse.get_mouse_position()

    print("\nTesting left click...")

    print(
        mouse.click(
            position["x"],
            position["y"],
            window.title
        )
    )

    time.sleep(2)

    print("\nTesting right click...")

    print(
        mouse.right_click(
            position["x"],
            position["y"],
            window.title
        )
    )

else:

    print("Notepad is not active. Click test cancelled.")

print("\nMouse automation test completed.")


import time

from automation.screen_controller import ScreenController


screen = ScreenController()


print("\nCapturing full desktop in 5 seconds...")

time.sleep(5)

result = screen.capture_screen()

print("\nDesktop screenshot result:")
print(result)


print("\nOpen any application.")
print("Capturing active window in 10 seconds...")

time.sleep(10)

result = screen.capture_active_window()

print("\nActive window screenshot result:")
print(result)


print("\nScreen capture test completed.")
from automation.desktop_controller import DesktopController


desktop = DesktopController()

print("\nAvailable applications:")

for app in desktop.list_applications():
    print("-", app)


while True:

    command = input("\nApplication to open: ").strip()

    if command.lower() == "exit":
        break

    result = desktop.open_application(command)

    print(result)
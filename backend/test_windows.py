from automation.window_controller import WindowController


controller = WindowController()


while True:

    print("\n==============================")
    print("     CHARLIE WINDOW MANAGER")
    print("==============================")

    print("1. List open windows")
    print("2. Get active window")
    print("3. Activate window")
    print("4. Minimize window")
    print("5. Maximize window")
    print("6. Restore window")
    print("7. Exit")

    choice = input("\nSelect an option: ").strip()

    if choice == "1":

        print("\nOpen windows:")

        for window in controller.list_windows():

            print("-", window)

    elif choice == "2":

        print(controller.get_active_window())

    elif choice in ["3", "4", "5", "6"]:

        title = input("Enter window name: ")

        actions = {
            "3": "activate",
            "4": "minimize",
            "5": "maximize",
            "6": "restore"
        }

        result = controller.manage_window(
            title,
            actions[choice]
        )

        print(result)

    elif choice == "7":

        break

    else:

        print("Invalid option.")
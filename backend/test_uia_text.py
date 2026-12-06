from automation.uia_controller import UIAController


uia = UIAController()


while True:

    print("\n================================")
    print("    CHARLIE DIRECT TEXT INPUT")
    print("================================")

    print("1. List windows")
    print("2. Discover text fields")
    print("3. Set text")
    print("4. Read text")
    print("5. Exit")

    choice = input("\nSelect an option: ").strip()

    if choice == "1":

        result = uia.list_windows()

        print(result)

    elif choice == "2":

        title = input("Enter window name: ")

        result = uia.inspect_controls(title)

        if result["status"] == "success":

            print("\nAvailable text fields:")

            for control in result["controls"]:

                if control["control_type"] == "Edit":

                    print(control)

        else:

            print(result)

    elif choice == "3":

        title = input("Enter window name: ")

        control = input("Enter control name or automation ID: ")

        text = input("Enter text: ")

        result = uia.set_text(
            title,
            control,
            text
        )

        print(result)

    elif choice == "4":

        title = input("Enter window name: ")

        control = input("Enter control name or automation ID: ")

        print(
            uia.get_text(title, control)
        )

    elif choice == "5":

        break

    else:

        print("Invalid option.")
from automation.uia_controller import UIAController


uia = UIAController()


while True:

    print("\n================================")
    print("     CHARLIE UI AUTOMATION")
    print("================================")

    print("1. List windows")
    print("2. Inspect application controls")
    print("3. Invoke Calculator button")
    print("4. Exit")

    choice = input("\nSelect an option: ").strip()

    if choice == "1":

        result = uia.list_windows()

        if result["status"] == "success":

            for window in result["windows"]:
                print(window)

        else:

            print(result)

    elif choice == "2":

        title = input("Enter window name: ")

        result = uia.inspect_controls(title)

        if result["status"] == "success":

            print("\nApplication:", result["window"])

            print("\nDiscovered controls:")

            for control in result["controls"]:
                print(control)

        else:

            print(result)

    elif choice == "3":

        button = input("Enter Calculator button name: ")

        result = uia.invoke_button(
            "Calculator",
            button
        )

        print(result)

    elif choice == "4":

        break

    else:

        print("Invalid option.")
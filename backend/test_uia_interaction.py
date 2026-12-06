from automation.uia_controller import UIAController


uia = UIAController()


while True:

    print("\n================================")
    print("    CHARLIE CONTROL INTERACTION")
    print("================================")

    print("1. List windows")
    print("2. Find matching controls")
    print("3. Set text")
    print("4. Interact with control")
    print("5. Exit")

    choice = input("\nSelect an option: ").strip()

    if choice == "1":

        print(uia.list_windows())

    elif choice == "2":

        title = input("Enter window name: ")
        keyword = input("Enter search keyword: ").lower()

        result = uia.inspect_controls(title)

        if result["status"] == "success":

            print("\nMatching controls:")

            for control in result["controls"]:

                name = control.get("name") or ""

                if keyword in name.lower():

                    print(control)

        else:

            print(result)

    elif choice == "3":

        title = input("Enter window name: ")
        control = input("Enter control name: ")
        text = input("Enter text: ")

        print(
            uia.set_text(title, control, text)
        )

    elif choice == "4":

        title = input("Enter window name: ")
        control = input("Enter exact control name: ")
        control_type = input(
            "Enter control type (optional): "
        ).strip()

        print(
            uia.interact_control(
                title,
                control,
                control_type or None
            )
        )

    elif choice == "5":

        break

    else:

        print("Invalid option.")
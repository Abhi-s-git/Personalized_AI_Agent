import asyncio

from tools.registry import ToolRegistry
from tools.uia_tools import register_uia_tools
from automation.uia_controller import UIAController


async def main():

    registry = ToolRegistry()

    uia = UIAController()

    register_uia_tools(registry, uia)

    print("\nRegistered UI Automation tools:")

    for tool in registry.list_tools():

        print(tool)

    print("\nRegistered permissions:")

    for name, permission in registry.list_permissions().items():

        print(f"{name}: {permission}")

    print("\nTEST 1: Discover windows")

    result = await registry.execute(
        "discover_windows",
        {}
    )

    print(result)

    print("\nTEST 2: Discover Calculator controls")

    result = await registry.execute(
        "discover_controls",
        {
            "title": "Calculator"
        }
    )

    if result["status"] == "success":

        for control in result["controls"]:

            if control["control_type"] == "Button":

                print(control)

    else:

        print(result)

    print("\nTEST 3: Direct control interaction")

    arguments = {
        "title": "Calculator",
        "control_name": "Five",
        "control_type": "Button"
    }

    result = await registry.execute(
        "interact_control",
        arguments
    )

    print(result)

    if result["status"] == "confirmation_required":

        request_id = result["request_id"]

        choice = input(
            "\nApprove pressing Five? (yes/no): "
        ).strip().lower()

        if choice == "yes":

            approval = registry.approve_request(
                request_id
            )

            print(approval)

            if approval["status"] == "approved":

                result = await registry.execute(
                    "interact_control",
                    arguments,
                    approval_id=request_id
                )

                print(result)

        else:

            print(
                registry.reject_request(request_id)
            )


if __name__ == "__main__":

    asyncio.run(main())
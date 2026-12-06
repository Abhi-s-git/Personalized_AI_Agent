import asyncio
import json

from ai.planner import CharliePlanner
from ai.task_executor import TaskExecutor

from security.plan_validator import PlanValidator

from automation.uia_controller import UIAController

from tools.registry import ToolRegistry
from security.permissions import PermissionLevel


async def main():

    planner = CharliePlanner()
    validator = PlanValidator()
    uia = UIAController()
    registry = ToolRegistry()
    executor = TaskExecutor(registry)

    # Calculator-only test boundary.
    # Prevent unrelated application interactions.

    window = uia.find_window("Calculator")

    original_handle = window.handle
    original_pid = window.process_id()

    def verify_target():

        current = uia.find_window("Calculator")

        if (
            current.handle != original_handle
            or current.process_id() != original_pid
        ):

            raise RuntimeError(
                "Calculator window identity changed."
            )

    def calculator_interaction(
        title,
        control_name,
        control_type=None
    ):

        if title != "Calculator":

            return {
                "status": "blocked",
                "message": "Application outside test scope."
            }

        verify_target()

        return uia.interact_control(
            title,
            control_name,
            control_type
        )

    registry.register(
        name="interact_control",
        description="Invoke a discovered Calculator control.",
        parameters={
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "control_name": {"type": "string"},
                "control_type": {"type": "string"}
            },
            "required": ["title", "control_name"]
        },
        handler=calculator_interaction,
        permission=PermissionLevel.CONFIRMATION_REQUIRED
    )

    print("\n================================")
    print("    CHARLIE AUTONOMOUS AGENT")
    print("================================")

    while True:

        objective = input(
            "\nYou: "
        ).strip()

        if objective.lower() in ("exit", "quit"):

            break

        if not objective:

            continue

        try:

            verify_target()

        except Exception as error:

            print(error)
            break

        print("\n[1] Discovering application controls...")

        context = uia.inspect_controls("Calculator")

        if (
            context.get("status") != "success"
            or not context.get("controls")
        ):

            print("Application controls unavailable.")
            continue

        print("\n[2] Generating task plan...")

        result = await planner.create_plan(
            objective,
            context
        )

        if result.get("status") != "success":

            print(result)
            continue

        plan = result["plan"]

        print("\n[3] Validating task plan...")

        validation = validator.validate(
            plan,
            context
        )

        if validation.get("status") != "valid":

            print(validation)
            continue

        print("\n================================")
        print("       TASK APPROVAL")
        print("================================")

        print("Your objective:", objective)

        print("\nProposed actions:")

        for index, (tool, arguments) in enumerate(
            validation["actions"],
            start=1
        ):

            print(f"\nStep {index}: {tool}")
            print(json.dumps(arguments, indent=4))

        choice = input(
            "\nApprove entire task? (yes/no): "
        ).strip().lower()

        if choice != "yes":

            print("Charlie: Task rejected.")
            continue

        print("\n[4] Executing approved task...")

        execution = await executor.execute_plan(
            objective,
            validation
        )

        print("\n================================")
        print("       EXECUTION RESULT")
        print("================================")

        print(json.dumps(execution, indent=4))

        if execution["status"] == "success":

            print(
                "\nCharlie: All approved actions "
                "were executed successfully."
            )

            print(
                "Please check Calculator to verify "
                "the displayed result."
            )

        else:

            print(
                "\nCharlie: Task stopped because "
                "an action failed."
            )


if __name__ == "__main__":

    try:

        asyncio.run(main())

    except KeyboardInterrupt:

        print("\nCharlie stopped.")
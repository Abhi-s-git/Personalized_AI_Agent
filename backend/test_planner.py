import asyncio
import json

from security.plan_validator import PlanValidator
from ai.planner import CharliePlanner
from automation.uia_controller import UIAController


async def main():

    planner = CharliePlanner()
    validator = PlanValidator()
    uia = UIAController()

    print("\nDiscovering Calculator controls...")

    context = uia.inspect_controls("Calculator")

    if context.get("status") != "success":

        print(context)
        return

    if not context.get("controls"):

        print("No accessible controls found.")
        return

    print(
        "Discovered controls:",
        len(context["controls"])
    )

    print("\n================================")
    print("       CHARLIE TASK PLANNER")
    print("================================")

    while True:

        objective = input(
            "\nEnter your objective: "
        ).strip()

        if objective.lower() in ("exit", "quit"):

            break

        if not objective:

            continue

        # Refresh application context for each task.

        context = uia.inspect_controls("Calculator")

        if (
            context.get("status") != "success"
            or not context.get("controls")
        ):

            print("Application controls unavailable.")
            continue

        # Generate task plan.

        print("\nGenerating task plan...")

        result = await planner.create_plan(
            objective,
            context
        )

        if result["status"] != "success":

            print(result)
            continue

        plan = result["plan"]

        print("\nGenerated plan:")

        print(json.dumps(plan, indent=4))

        # Validate the generated plan.

        print("\nValidating generated plan...")

        validation = validator.validate(
            plan,
            context
        )

        print(json.dumps(validation, indent=4))

        if validation["status"] != "valid":

            print("\nTask plan rejected.")
            continue

        print("\nTask plan validated successfully.")

        # Display the validated execution plan.

        print("\nExecutable:", plan["executable"])

        print("Reason:", plan["reason"])

        print("\nExecution sequence:")

        for step in plan["steps"]:

            print(
                f"Step {step['step']}: "
                f"{step['description']}"
            )

            print("Tool:", step["tool"])

            print("Arguments:", step["arguments"])

        print("\nPlanning completed.")
        print("No actions have been executed.")


if __name__ == "__main__":

    asyncio.run(main())
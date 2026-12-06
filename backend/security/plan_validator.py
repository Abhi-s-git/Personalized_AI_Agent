from copy import deepcopy


class PlanValidator:

    def __init__(self):

        self.allowed_tools = {
            "interact_control"
        }

        self.max_steps = 20

        print("Plan validator initialized!")

    def failure(self, message):

        return {
            "status": "invalid",
            "message": message
        }

    def validate(self, plan, context):

        if not isinstance(plan, dict):

            return self.failure("Invalid plan format.")

        if plan.get("executable") is not True:

            return self.failure(
                "Planner marked this task as not executable."
            )

        if context.get("status") != "success":

            return self.failure(
                "Application context unavailable."
            )

        window_title = context.get("window")

        controls = context.get("controls", [])

        if not window_title or not controls:

            return self.failure(
                "Application controls unavailable."
            )

        steps = plan.get("steps", [])

        if not isinstance(steps, list) or not steps:

            return self.failure("Task plan is empty.")

        if len(steps) > self.max_steps:

            return self.failure(
                "Task exceeds maximum allowed steps."
            )

        validated_actions = []

        for index, step in enumerate(steps, start=1):

            print(f"[Validator] Checking step {index}")

            if not isinstance(step, dict):

                return self.failure(
                    f"Invalid step format: {index}"
                )

            if step.get("step") != index:

                return self.failure(
                    "Invalid step sequence."
                )

            tool = step.get("tool")

            arguments = step.get("arguments")

            if tool not in self.allowed_tools:

                return self.failure(
                    f"Unsupported tool: {tool}"
                )

            if not isinstance(arguments, dict):

                return self.failure(
                    "Invalid tool arguments."
                )

            allowed_arguments = {
                "title",
                "control_name",
                "control_type"
            }

            if not set(arguments).issubset(
                allowed_arguments
            ):

                return self.failure(
                    "Unexpected tool arguments."
                )

            title = arguments.get("title")

            control_name = arguments.get("control_name")

            control_type = arguments.get("control_type")

            if not isinstance(title, str):

                return self.failure("Invalid window title.")

            if title != window_title:

                return self.failure(
                    f"Unauthorized application: {title}"
                )

            if (
                not isinstance(control_name, str)
                or not control_name.strip()
            ):

                return self.failure(
                    "Invalid control identifier."
                )

            if control_type is not None:

                if not isinstance(control_type, str):

                    return self.failure(
                        "Invalid control type."
                    )

            matches = []

            query = control_name.strip().lower()

            for control in controls:

                name = (
                    control.get("name") or ""
                ).lower()

                automation_id = (
                    control.get("automation_id") or ""
                ).lower()

                actual_type = control.get("control_type")

                if control.get("enabled") is not True:

                    continue

                if control_type and actual_type != control_type:

                    continue

                if query in (name, automation_id):

                    matches.append(control)

            if not matches:

                return self.failure(
                    f"Control not discovered: {control_name}"
                )

            if len(matches) > 1:

                return self.failure(
                    f"Ambiguous control: {control_name}"
                )

            validated_actions.append(
                (
                    tool,
                    deepcopy(arguments)
                )
            )

            print(f"[Validator] Step {index} passed.")

        return {
            "status": "valid",
            "total_steps": len(validated_actions),
            "actions": validated_actions
        }
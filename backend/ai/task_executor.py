class TaskExecutor:

    def __init__(self, registry):

        self.registry = registry

        print("Task executor initialized!")

    async def execute_plan(self, objective, validation):

        if validation.get("status") != "valid":

            return {
                "status": "error",
                "message": "Task plan is not validated."
            }

        actions = validation.get("actions", [])

        if not actions:

            return {
                "status": "error",
                "message": "No executable actions."
            }

        completed_steps = []

        try:

            self.registry.task_scope.create_scope(
                objective=objective,
                allowed_actions=actions,
                duration=120,
                max_actions=len(actions)
            )

            for index, (tool, arguments) in enumerate(
                actions,
                start=1
            ):

                if not self.registry.task_scope.is_active():

                    return {
                        "status": "failed",
                        "message": "Task authorization expired.",
                        "completed_steps": completed_steps
                    }

                print(
                    f"\n[Executor] Step "
                    f"{index}/{len(actions)}"
                )

                print("Tool:", tool)
                print("Arguments:", arguments)

                result = await self.registry.execute(
                    tool,
                    arguments
                )

                print("Result:", result)

                if result.get("status") != "success":

                    if result.get("status") == "confirmation_required":

                        self.registry.reject_request(
                            result["request_id"]
                        )

                    return {
                        "status": "failed",
                        "failed_step": index,
                        "completed_steps": completed_steps,
                        "error": result
                    }

                completed_steps.append({
                    "step": index,
                    "tool": tool,
                    "arguments": arguments,
                    "result": result
                })

            return {
                "status": "success",
                "objective": objective,
                "completed_steps": len(completed_steps),
                "total_steps": len(actions),
                "result_verified": False
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error),
                "completed_steps": completed_steps
            }

        finally:

            self.registry.task_scope.clear_scope()

            print("\n[Executor] Task scope cleared.")
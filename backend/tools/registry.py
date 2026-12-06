import inspect

from security.task_scope import TaskScopeManager

from security.permissions import (
    PermissionManager,
    PermissionLevel
)

from security.action_policy import ActionPolicy
from security.confirmation import ConfirmationManager


class ToolRegistry:

    def __init__(self):

        self.tools = {}

        self.permissions = PermissionManager()

        self.action_policy = ActionPolicy()

        self.confirmations = ConfirmationManager()

        self.task_scope = TaskScopeManager()

    def register(
        self,
        name,
        description,
        parameters,
        handler,
        permission=PermissionLevel.BLOCKED
    ):

        if name in self.tools:
            raise ValueError(f"Tool '{name}' already exists.")

        if not callable(handler):
            raise TypeError("Tool handler must be callable.")

        self.permissions.register_permission(
            name,
            permission
        )

        self.tools[name] = {
            "name": name,
            "description": description,
            "parameters": parameters,
            "handler": handler
        }

        print(
            f"Tool registered: {name} "
            f"[{PermissionLevel(permission).value}]"
        )

    def get_tool_definitions(self):

        return [
            {
                "name": tool["name"],
                "description": tool["description"],
                "parameters": tool["parameters"]
            }
            for tool in self.tools.values()
        ]

    async def execute(
        self,
        name,
        arguments,
        approval_id=None
    ):

        scope_active = self.task_scope.is_active()

        if name not in self.tools:

            if scope_active:
                self.task_scope.clear_scope()

            return {
                "status": "error",
                "message": f"Unknown tool: {name}"
            }

        if not isinstance(arguments, dict):

            if scope_active:
                self.task_scope.clear_scope()

            return {
                "status": "error",
                "message": "Arguments must be a dictionary."
            }

        tool_permission = PermissionLevel(
            self.permissions.check_permission(name)["permission"]
        )

        action_permission = self.action_policy.evaluate(
            name,
            arguments
        )

        print(
            f"[Permission] {name}: "
            f"{tool_permission.value}"
        )

        print(
            f"[Action Policy] {name}: "
            f"{action_permission.value}"
        )

        # Blocked actions always remain blocked.

        if PermissionLevel.BLOCKED in (
            tool_permission,
            action_permission
        ):

            if scope_active:
                self.task_scope.clear_scope()

            return {
                "status": "blocked",
                "tool": name,
                "message": "Action is not permitted."
            }

        requires_confirmation = (
            PermissionLevel.CONFIRMATION_REQUIRED in (
                tool_permission,
                action_permission
            )
        )

        # Enforce the approved task sequence first.

        if scope_active:

            if (
                approval_id is not None
                or name != "interact_control"
                or not self.task_scope.authorize(
                    name,
                    arguments
                )
            ):

                self.task_scope.clear_scope()

                return {
                    "status": "blocked",
                    "message": (
                        "Action does not match the approved "
                        "task sequence. Task scope terminated."
                    )
                }

            print("[Authorization] Task scope accepted.")

        # Handle individual action approvals when
        # no task scope is active.

        elif requires_confirmation:

            if approval_id is not None:

                approved = (
                    self.confirmations.consume_approval(
                        approval_id,
                        name,
                        arguments
                    )
                )

                if not approved:

                    return {
                        "status": "error",
                        "message": "Invalid or expired approval."
                    }

                print(
                    "[Authorization] "
                    "Individual approval accepted."
                )

            else:

                return self.confirmations.create_request(
                    name,
                    arguments
                )

        # Execute the authorized tool.

        handler = self.tools[name]["handler"]

        try:

            if inspect.iscoroutinefunction(handler):

                result = await handler(**arguments)

            else:

                result = handler(**arguments)

            # Stop scoped execution if an action fails.

            if scope_active:

                if (
                    not isinstance(result, dict)
                    or result.get("status") != "success"
                ):

                    self.task_scope.clear_scope()

                    print(
                        "[Authorization] Task scope terminated "
                        "because an action failed."
                    )

            return result

        except Exception as error:

            if scope_active:
                self.task_scope.clear_scope()

            return {
                "status": "error",
                "message": str(error)
            }

    def approve_request(self, request_id):

        return self.confirmations.approve(request_id)

    def reject_request(self, request_id):

        return self.confirmations.reject(request_id)

    def list_tools(self):

        return list(self.tools.keys())

    def list_permissions(self):

        return self.permissions.list_permissions()
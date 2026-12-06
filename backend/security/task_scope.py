import time
import uuid
from copy import deepcopy


class TaskScopeManager:

    def __init__(self):

        self.active_scope = None

        print("Task scope manager initialized!")

    def create_scope(
        self,
        objective,
        allowed_actions,
        duration=120,
        max_actions=20
    ):

        if self.is_active():
            raise RuntimeError("A task scope already exists.")

        if duration <= 0 or max_actions <= 0:
            raise ValueError("Invalid scope limits.")

        actions = deepcopy(list(allowed_actions))

        if not actions:
            raise ValueError("Task plan cannot be empty.")

        if len(actions) > max_actions:
            raise ValueError("Task exceeds action limit.")

        self.active_scope = {
            "task_id": str(uuid.uuid4()),
            "objective": objective,
            "allowed_actions": actions,
            "current_step": 0,
            "expires_at": time.monotonic() + duration
        }

        return self.active_scope["task_id"]

    def is_active(self):

        if self.active_scope is None:
            return False

        scope = self.active_scope

        if time.monotonic() >= scope["expires_at"]:

            self.clear_scope()

            return False

        if scope["current_step"] >= len(
            scope["allowed_actions"]
        ):

            self.clear_scope()

            return False

        return True

    def authorize(self, tool_name, arguments):

        if not self.is_active():
            return False

        scope = self.active_scope

        expected_name, expected_arguments = (
            scope["allowed_actions"][scope["current_step"]]
        )

        if tool_name != expected_name:
            return False

        if arguments != expected_arguments:
            return False

        scope["current_step"] += 1

        print(
            f"[Task Scope] Authorized step "
            f"{scope['current_step']}/"
            f"{len(scope['allowed_actions'])}"
        )

        return True

    def get_scope(self):

        if not self.is_active():
            return None

        scope = self.active_scope

        return {
            "task_id": scope["task_id"],
            "objective": scope["objective"],
            "completed_authorizations": scope["current_step"],
            "total_actions": len(scope["allowed_actions"]),
            "remaining_actions": (
                len(scope["allowed_actions"])
                - scope["current_step"]
            ),
            "remaining_seconds": max(
                0,
                int(scope["expires_at"] - time.monotonic())
            )
        }

    def clear_scope(self):

        self.active_scope = None
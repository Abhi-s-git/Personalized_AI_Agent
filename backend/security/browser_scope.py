import time
import uuid

from urllib.parse import urlparse


class BrowserTaskScope:

    def __init__(self):

        self.active_scope = None

        print("Browser task scope initialized!")

    def create_scope(
        self,
        objective,
        allowed_domains,
        duration=300,
        max_actions=30
    ):

        if self.is_active():
            raise RuntimeError(
                "A browser task is already active."
            )

        domains = {
            domain.lower().strip().rstrip(".")
            for domain in allowed_domains
            if domain.strip()
        }

        if not domains:
            raise ValueError(
                "At least one domain is required."
            )

        if duration <= 0 or max_actions <= 0:
            raise ValueError("Invalid task limits.")

        self.active_scope = {
            "task_id": str(uuid.uuid4()),
            "objective": objective,
            "allowed_domains": domains,
            "expires_at": time.monotonic() + duration,
            "max_actions": max_actions,
            "actions_used": 0
        }

        print("[Browser Scope] Task authorized.")

        return self.active_scope["task_id"]

    def is_active(self):

        if self.active_scope is None:
            return False

        scope = self.active_scope

        if time.monotonic() >= scope["expires_at"]:
            self.clear_scope()
            return False

        if scope["actions_used"] >= scope["max_actions"]:
            self.clear_scope()
            return False

        return True

    def is_domain_allowed(self, url):

        if not self.is_active():
            return False

        try:

            parsed = urlparse(url)

            if parsed.scheme != "https":
                return False

            if parsed.username or parsed.password:
                return False

            if parsed.port not in (None, 443):
                return False

            hostname = (
                parsed.hostname or ""
            ).lower().rstrip(".")

            return hostname in (
                self.active_scope["allowed_domains"]
            )

        except ValueError:
            return False

    def authorize_navigation(self, url):

        if not self.is_domain_allowed(url):
            return False

        return self.consume_action()

    def consume_action(self):

        if not self.is_active():
            return False

        self.active_scope["actions_used"] += 1

        print(
            "[Browser Scope] Authorized action:",
            self.active_scope["actions_used"],
            "/",
            self.active_scope["max_actions"]
        )

        return True

    def get_scope(self):

        if not self.is_active():
            return None

        scope = self.active_scope

        return {
            "task_id": scope["task_id"],
            "objective": scope["objective"],
            "allowed_domains": sorted(
                scope["allowed_domains"]
            ),
            "actions_used": scope["actions_used"],
            "max_actions": scope["max_actions"],
            "remaining_seconds": max(
                0,
                int(
                    scope["expires_at"]
                    - time.monotonic()
                )
            )
        }

    def clear_scope(self):

        self.active_scope = None

        print("[Browser Scope] Task scope cleared.")
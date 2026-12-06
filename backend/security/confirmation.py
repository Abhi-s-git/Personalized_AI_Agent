import time
import uuid
import json
import hashlib


class ConfirmationManager:

    def __init__(self):

        self.pending_requests = {}

        self.approved_requests = {}

        self.expiry_seconds = 60

        print("Confirmation manager initialized!")

    def generate_signature(self, tool_name, arguments):

        payload = json.dumps(
            {
                "tool": tool_name,
                "arguments": arguments
            },
            sort_keys=True
        )

        return hashlib.sha256(
            payload.encode("utf-8")
        ).hexdigest()

    def create_request(self, tool_name, arguments):

        request_id = str(uuid.uuid4())

        signature = self.generate_signature(
            tool_name,
            arguments
        )

        self.pending_requests[request_id] = {
            "signature": signature,
            "expires_at": time.monotonic() + self.expiry_seconds
        }

        return {
            "status": "confirmation_required",
            "request_id": request_id,
            "tool": tool_name,
            "arguments": json.loads(json.dumps(arguments)),
            "expires_in": self.expiry_seconds
        }

    def approve(self, request_id):

        request = self.pending_requests.pop(
            request_id,
            None
        )

        if request is None:
            return {
                "status": "error",
                "message": "Request not found."
            }

        if time.monotonic() > request["expires_at"]:
            return {
                "status": "expired"
            }

        self.approved_requests[request_id] = request

        return {
            "status": "approved",
            "request_id": request_id
        }

    def reject(self, request_id):

        self.pending_requests.pop(request_id, None)

        self.approved_requests.pop(request_id, None)

        return {
            "status": "rejected",
            "request_id": request_id
        }

    def consume_approval(
        self,
        request_id,
        tool_name,
        arguments
    ):

        request = self.approved_requests.pop(
            request_id,
            None
        )

        if request is None:
            return False

        if time.monotonic() > request["expires_at"]:
            return False

        signature = self.generate_signature(
            tool_name,
            arguments
        )

        return request["signature"] == signature
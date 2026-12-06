from security.confirmation import ConfirmationManager


manager = ConfirmationManager()

arguments = {
    "recipient": "Test Contact",
    "message": "Hello from Charlie"
}


print("\nTEST 1: Create confirmation request")

request = manager.create_request(
    "send_message",
    arguments
)

print(request)

request_id = request["request_id"]


print("\nTEST 2: User confirmation")

choice = input(
    "Approve this action? (yes/no): "
).strip().lower()


if choice == "yes":

    print(manager.approve(request_id))

else:

    print(manager.reject(request_id))


print("\nTEST 3: Validate approval")

allowed = manager.consume_approval(
    request_id,
    "send_message",
    arguments
)

print("Execution allowed:", allowed)


print("\nTEST 4: Attempt to reuse approval")

allowed = manager.consume_approval(
    request_id,
    "send_message",
    arguments
)

print("Execution allowed:", allowed)


print("\nTEST 5: Attempt to change approved arguments")

request = manager.create_request(
    "send_message",
    arguments
)

request_id = request["request_id"]

manager.approve(request_id)

allowed = manager.consume_approval(
    request_id,
    "send_message",
    {
        "recipient": "Different Contact",
        "message": "Different message"
    }
)

print("Modified action allowed:", allowed)
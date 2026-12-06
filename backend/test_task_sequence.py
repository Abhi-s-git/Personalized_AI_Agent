from security.task_scope import TaskScopeManager


manager = TaskScopeManager()


def arguments(control):

    return {
        "title": "Calculator",
        "control_name": control
    }


controls = [
    "Five",
    "Plus",
    "Eight",
    "Equals"
]

actions = [
    ("interact_control", arguments(control))
    for control in controls
]


manager.create_scope(
    objective="Calculate 5 + 8",
    allowed_actions=actions,
    duration=120,
    max_actions=4
)


def test(label, tool, args, expected):

    print(f"\n{label}")

    result = manager.authorize(tool, args)

    print("Authorized:", result)

    assert result == expected


test(
    "TEST 1: Skip directly to Equals",
    "interact_control",
    arguments("Equals"),
    False
)

test(
    "TEST 2: Execute first step",
    "interact_control",
    arguments("Five"),
    True
)

test(
    "TEST 3: Repeat completed step",
    "interact_control",
    arguments("Five"),
    False
)

test(
    "TEST 4: Attempt unrelated application",
    "interact_control",
    {
        "title": "WhatsApp",
        "control_name": "Send"
    },
    False
)

test(
    "TEST 5: Execute second step",
    "interact_control",
    arguments("Plus"),
    True
)

test(
    "TEST 6: Execute third step",
    "interact_control",
    arguments("Eight"),
    True
)

test(
    "TEST 7: Execute final step",
    "interact_control",
    arguments("Equals"),
    True
)

test(
    "TEST 8: Execute after task completion",
    "interact_control",
    arguments("Five"),
    False
)

assert not manager.is_active()

print("\nActive scope:", manager.is_active())

print("\nALL SEQUENCE TESTS PASSED")
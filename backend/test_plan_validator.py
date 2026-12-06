from copy import deepcopy
from security.plan_validator import PlanValidator


validator = PlanValidator()

context = {
    "status": "success",
    "window": "Calculator",
    "controls": [
        {
            "name": "Five",
            "automation_id": "num5Button",
            "control_type": "Button",
            "enabled": True
        }
    ]
}

valid_plan = {
    "objective": "Press Five",
    "executable": True,
    "steps": [
        {
            "step": 1,
            "tool": "interact_control",
            "arguments": {
                "title": "Calculator",
                "control_name": "Five",
                "control_type": "Button"
            }
        }
    ]
}


def test(label, plan, expected):

    print(f"\n{label}")

    result = validator.validate(plan, context)

    print(result)

    assert result["status"] == expected


test(
    "TEST 1: Valid plan",
    valid_plan,
    "valid"
)


invalid_control = deepcopy(valid_plan)

invalid_control["steps"][0]["arguments"][
    "control_name"
] = "UnknownButton"

test(
    "TEST 2: Invented control",
    invalid_control,
    "invalid"
)


invalid_app = deepcopy(valid_plan)

invalid_app["steps"][0]["arguments"][
    "title"
] = "WhatsApp"

test(
    "TEST 3: Unauthorized application",
    invalid_app,
    "invalid"
)


invalid_tool = deepcopy(valid_plan)

invalid_tool["steps"][0]["tool"] = (
    "execute_shell_command"
)

test(
    "TEST 4: Unauthorized tool",
    invalid_tool,
    "invalid"
)


invalid_sequence = deepcopy(valid_plan)

invalid_sequence["steps"][0]["step"] = 5

test(
    "TEST 5: Invalid sequence",
    invalid_sequence,
    "invalid"
)


print("\nALL VALIDATION TESTS PASSED")
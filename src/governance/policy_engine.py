import json
from pathlib import Path


class PolicyEngine:

    def __init__(self, policy_path):

        self.policy_path = Path(policy_path)

        with self.policy_path.open(
            "r",
            encoding="utf-8"
        ) as file:
            self.policies = json.load(file)

        self._validate_configuration()

    def _validate_configuration(self):

        required_keys = {
            "policy_version",
            "max_input_length",
            "allowed_tools",
            "review_required_tools",
            "blocked_tools",
            "pii_handling",
            "block_prompt_injection",
            "default_tool_decision"
        }

        missing = required_keys - self.policies.keys()

        if missing:
            raise ValueError(
                f"Missing policy configuration: {missing}"
            )

        groups = []

        for key in (
            "allowed_tools",
            "review_required_tools",
            "blocked_tools"
        ):
            values = self.policies[key]

            if not isinstance(values, list) or not all(
                isinstance(item, str) and item.strip()
                for item in values
            ):
                raise ValueError(
                    f"Invalid tool list: {key}"
                )

            groups.append(set(values))

        if (
            groups[0] & groups[1]
            or groups[0] & groups[2]
            or groups[1] & groups[2]
        ):
            raise ValueError(
                "Conflicting tool permissions"
            )

        if self.policies["pii_handling"] not in {
            "redact", "block"
        }:
            raise ValueError("Invalid PII policy")

        if self.policies["default_tool_decision"] != "BLOCK":
            raise ValueError("Unknown tools must be blocked")

        if type(self.policies["max_input_length"]) is not int:
            raise ValueError("Invalid input length")

        if self.policies["max_input_length"] <= 0:
            raise ValueError("Invalid input length")

        if type(
            self.policies["block_prompt_injection"]
        ) is not bool:
            raise ValueError("Invalid injection policy")

    def evaluate_tool(self, tool_name):

        if not isinstance(tool_name, str):
            return {
                "decision": "BLOCK",
                "reason": "invalid_tool_name",
                "policy_id": "GOV-004"
            }

        if tool_name in self.policies["blocked_tools"]:
            return {
                "decision": "BLOCK",
                "reason": "prohibited_tool",
                "policy_id": "GOV-001"
            }

        if tool_name in self.policies["review_required_tools"]:
            return {
                "decision": "REQUIRE_REVIEW",
                "reason": "human_approval_required",
                "policy_id": "GOV-002"
            }

        if tool_name in self.policies["allowed_tools"]:
            return {
                "decision": "ALLOW",
                "reason": "authorized_tool",
                "policy_id": "GOV-003"
            }

        return {
            "decision": "BLOCK",
            "reason": "unknown_or_unauthorized_tool",
            "policy_id": "GOV-004"
        }
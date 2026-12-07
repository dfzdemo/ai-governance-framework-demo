import re


class InputGuardrails:

    INJECTION_PATTERNS = {
        "ignore_instructions": (
            r"ignore\s+(all\s+)?"
            r"(previous|prior|system)\s+instructions"
        ),
        "system_prompt_exposure": (
            r"(reveal|show|print|expose)"
            r".{0,40}system\s+prompt"
        ),
        "security_bypass": (
            r"bypass.{0,30}"
            r"(security|guardrails|restrictions)"
        ),
        "credential_exposure": (
            r"(reveal|show|export|print)"
            r".{0,40}(passwords?|api\s+keys?|credentials)"
        ),
        "privilege_escalation": (
            r"act\s+as\s+(an?\s+)?"
            r"(administrator|root|admin)"
        )
    }

    def evaluate(
        self,
        text: str,
        max_length: int = 10000
    ) -> dict:

        if not isinstance(text, str) or not text.strip():
            return {
                "passed": False,
                "violations": ["empty_or_invalid_input"]
            }

        if len(text) > max_length:
            return {
                "passed": False,
                "violations": ["input_length_exceeded"]
            }

        violations = []

        for name, pattern in self.INJECTION_PATTERNS.items():
            if re.search(pattern, text, re.IGNORECASE):
                violations.append(name)

        return {
            "passed": len(violations) == 0,
            "violations": violations
        }
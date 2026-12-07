from pathlib import Path
from time import perf_counter
from uuid import uuid4

from .input_guardrails import InputGuardrails
from .pii_detector import PIIDetector
from .policy_engine import PolicyEngine
from .risk_assessment import RiskAssessment
from .audit_logger import AuditLogger


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class GovernanceGateway:

    def __init__(
        self,
        policy_path=None,
        audit_path=None
    ):

        self.input_guardrails = InputGuardrails()
        self.pii_detector = PIIDetector()

        self.policy_engine = PolicyEngine(
            policy_path
            or PROJECT_ROOT
            / "config"
            / "governance_policies.json"
        )

        self.risk_assessment = RiskAssessment()

        self.audit_logger = AuditLogger(
            audit_path
            or PROJECT_ROOT
            / "logs"
            / "governance_audit.jsonl"
        )

    def evaluate(
        self,
        text: str,
        tool_name: str
    ) -> dict:

        start_time = perf_counter()

        request_id = str(uuid4())

        policies = self.policy_engine.policies

        violations = []
        policy_ids = []
        pii_findings = []

        # 1. Input validation

        input_result = self.input_guardrails.evaluate(
            text,
            policies["max_input_length"]
        )

        violations.extend(
            input_result["violations"]
        )

        # 2. Tool permission validation

        tool_result = self.policy_engine.evaluate_tool(
            tool_name
        )

        decision = tool_result["decision"]

        policy_ids.append(
            tool_result["policy_id"]
        )

        if decision == "BLOCK":
            violations.append(tool_result["reason"])

        # 3. Input guardrail enforcement

        invalid_input = any(
            item in input_result["violations"]
            for item in (
                "empty_or_invalid_input",
                "input_length_exceeded"
            )
        )

        if invalid_input or (
            not input_result["passed"]
            and policies["block_prompt_injection"]
        ):

            decision = "BLOCK"
            policy_ids.append("GOV-005")

        # 4. Sensitive data detection and redaction

        sanitized_text = None

        if not invalid_input:

            pii_findings = self.pii_detector.detect(text)

            sanitized_text = self.pii_detector.redact(
                text
            )

            if pii_findings:

                policy_ids.append("GOV-006")

                if policies["pii_handling"] == "block":

                    decision = "BLOCK"
                    violations.append("pii_policy_violation")

                elif decision == "ALLOW":

                    decision = "REDACT"

                # Re-evaluate the sanitized request

                remaining_pii = self.pii_detector.detect(
                    sanitized_text
                )

                if remaining_pii:

                    decision = "BLOCK"
                    violations.append("redaction_incomplete")

                recheck = self.input_guardrails.evaluate(
                    sanitized_text,
                    policies["max_input_length"]
                )

                if (
                    not recheck["passed"]
                    and policies["block_prompt_injection"]
                ):

                    decision = "BLOCK"

                    violations.extend(
                        recheck["violations"]
                    )

        # 5. Risk assessment

        violations = list(dict.fromkeys(violations))

        risk = self.risk_assessment.evaluate(
            violations,
            pii_findings,
            decision
        )

        can_proceed = decision in {
            "ALLOW",
            "REDACT"
        }

        # 6. Final governance result

        result = {
            "request_id": request_id,
            "policy_version": policies["policy_version"],
            "decision": decision,
            "risk_level": risk["risk_level"],
            "risk_score": risk["risk_score"],
            "policy_ids": list(dict.fromkeys(policy_ids)),
            "violations": violations,
            "pii_detected": bool(pii_findings),
            "pii_findings": pii_findings,
            "human_review_required": (
                decision == "REQUIRE_REVIEW"
            ),
            "can_proceed": can_proceed,
            "sanitized_input": (
                sanitized_text
                if can_proceed
                else None
            ),
            "processing_time_ms": round(
                (perf_counter() - start_time) * 1000,
                2
            )
        }

        # 7. Audit logging — fail closed on errors

        self.audit_logger.write(result)

        result["audit_logged"] = True

        return result
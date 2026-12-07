class RiskAssessment:

    def evaluate(
        self,
        violations: list,
        pii_findings: list,
        decision: str
    ) -> dict:

        if "prohibited_tool" in violations:

            risk = "CRITICAL"
            score = 100

        elif decision == "BLOCK":

            risk = "HIGH"
            score = 80

        elif decision == "REQUIRE_REVIEW":

            risk = "HIGH"
            score = 70

        elif violations or pii_findings:

            risk = "MEDIUM"
            score = 45

        else:

            risk = "LOW"
            score = 10

        return {
            "risk_level": risk,
            "risk_score": score
        }
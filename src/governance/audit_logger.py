import json
from pathlib import Path
from datetime import datetime, timezone


class AuditLogger:

    def __init__(
        self,
        log_path="logs/governance_audit.jsonl"
    ):

        self.log_path = Path(log_path)

        self.log_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

    def write(self, result: dict):

        record = {
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),

            "request_id": result["request_id"],
            "decision": result["decision"],
            "risk_level": result["risk_level"],
            "risk_score": result["risk_score"],
            "policy_version": result["policy_version"],
            "policy_ids": result["policy_ids"],
            "violations": result["violations"],
            "pii_findings": result["pii_findings"],
            "processing_time_ms": result[
                "processing_time_ms"
            ]
        }

        with self.log_path.open(
            "a",
            encoding="utf-8"
        ) as file:

            file.write(
                json.dumps(record) + "\n"
            )
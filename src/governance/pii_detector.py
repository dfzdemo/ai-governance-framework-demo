import re


class PIIDetector:

    PATTERNS = {
        "EMAIL": (
            r"\b[A-Za-z0-9._%+-]+@"
            r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
        ),
        "PHONE": (
            r"(?<!\d)(?:\+91[-\s]?)?"
            r"[6-9]\d{9}(?!\d)"
        ),
        "IP_ADDRESS": (
            r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
        ),
        "SECRET": (
            r"\b(?:password|api[_ -]?key|"
            r"access[_ -]?token)"
            r"\s*[:=]\s*[^\s,;]+"
        )
    }

    def detect(self, text: str) -> list:

        findings = []

        for pii_type, pattern in self.PATTERNS.items():

            matches = re.findall(
                pattern,
                text,
                re.IGNORECASE
            )

            if matches:
                findings.append({
                    "type": pii_type,
                    "count": len(matches)
                })

        return findings

    def redact(self, text: str) -> str:

        sanitized_text = text

        for pii_type, pattern in self.PATTERNS.items():

            sanitized_text = re.sub(
                pattern,
                f"[REDACTED_{pii_type}]",
                sanitized_text,
                flags=re.IGNORECASE
            )

        return sanitized_text
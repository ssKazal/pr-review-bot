from dataclasses import dataclass

SEVERITY_ORDER = {"blocker": 0, "warning": 1, "nit": 2}


@dataclass
class Finding:
    category: str  # LOGIC | SECURITY | TESTS | STYLE
    severity: str  # blocker | warning | nit
    file: str
    line: int
    summary: str
    failure_scenario: str

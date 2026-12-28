from dataclasses import dataclass, field

SEVERITY_FIX = "修正推奨"
SEVERITY_CONFIRM = "ご確認"


@dataclass(frozen=True)
class Finding:
    start: int
    end: int
    severity: str
    rule: str
    message: str
    fix: str = field(default="", compare=False)
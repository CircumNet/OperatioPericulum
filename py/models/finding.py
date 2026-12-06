from dataclasses import dataclass, field, asdict
from enum import Enum
import uuid, datetime

class FindingType(str, Enum):
    OFFENSIVE = "offensive"
    DEFENSIVE = "defensive"
    DOC = "doc"

@dataclass
class Finding:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    type: str = FindingType.OFFENSIVE.value
    title: str = ""
    description: str = ""
    severity: str = "info"
    mitre: str | None = None
    evidence: dict = field(default_factory=dict)
    tags: list = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.datetime.utcnow().isoformat())

    def to_dict(self):
        return asdict(self)

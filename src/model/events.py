from dataclasses import dataclass
from datetime import datetime
from typing import Literal

EventCategory = Literal[
    "detect",
    "triage",
    "decision",
    "action",
    "contain",
    "recover",
    "close"
]

EventSource = Literal[
    "jira",
    "ir_report",
    "slack",
    "system"
]

ActorType = Literal[
    "human",
    "system",
    "unknown"
]

@dataclass(frozen=True)
class Event:
    timestamp: datetime
    category: EventCategory
    source: EventSource
    actor: ActorType
    description: str
    confidence: float  # 0.0 – 1.0


from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class EngagementEvent:
    """One engagement signal from an Instagram GDPR export."""

    kind: str  # save | share | like | comment | search
    timestamp: int | None = None
    actor: str | None = None  # username / account title when available
    text: str | None = None  # caption, comment body, search query
    href: str | None = None
    source_file: str = ""

    def signal_text(self) -> str:
        parts = [p for p in (self.actor, self.text) if p]
        return " | ".join(parts) if parts else (self.href or self.kind)


@dataclass
class SignalSummary:
    """Aggregated engagement ready for interest extraction."""

    total_events: int = 0
    by_kind: dict[str, int] = field(default_factory=dict)
    top_accounts: list[dict[str, Any]] = field(default_factory=list)
    top_terms: list[dict[str, Any]] = field(default_factory=list)
    searches: list[str] = field(default_factory=list)
    sample_snippets: list[str] = field(default_factory=list)
    time_span: dict[str, Any] = field(default_factory=dict)
    weight_priority: list[str] = field(default_factory=lambda: ["save", "share", "like"])

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Interest:
    name: str
    confidence: float
    evidence: list[str] = field(default_factory=list)
    related_accounts: list[str] = field(default_factory=list)
    plant: str | None = None  # garden metaphor label
    notes: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class GardenReport:
    """Final Hyper-REsonant Garden output."""

    title: str
    method: str
    interests: list[Interest]
    summary: SignalSummary

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "method": self.method,
            "interests": [i.to_dict() for i in self.interests],
            "summary": self.summary.to_dict(),
        }

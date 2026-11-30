from __future__ import annotations

from pathlib import Path

from hrg3000.llm.interests import extract_interests
from hrg3000.models import GardenReport
from hrg3000.parse.export import load_export, parse_engagement
from hrg3000.signals import aggregate


def grow_garden(
    export_path: str | Path,
    *,
    max_interests: int = 12,
    model: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
    force_heuristic: bool = False,
) -> GardenReport:
    """Full pipeline: Instagram export → engagement → interest garden."""
    root = load_export(export_path)
    events = parse_engagement(root)
    summary = aggregate(events)
    interests, method = extract_interests(
        summary,
        max_interests=max_interests,
        model=model,
        api_key=api_key,
        base_url=base_url,
        force_heuristic=force_heuristic,
    )
    return GardenReport(
        title="Hyper-REsonant Garden 3000",
        method=method,
        interests=interests,
        summary=summary,
    )

from __future__ import annotations

import json
import os
import re
from typing import Any

from hrg3000.llm.prompts import SYSTEM_PROMPT_API, user_prompt
from hrg3000.models import Interest, SignalSummary

# Lightweight plant metaphors for heuristic mode / fallbacks.
PLANTS = [
    "Lavender",
    "Sage",
    "Rosemary",
    "Mint",
    "Fern",
    "Moss",
    "Rose",
    "Sunflower",
    "Ivy",
    "Bamboo",
    "Thyme",
    "Basil",
    "Daisy",
    "Willow",
    "Cedar",
]


def extract_interests(
    summary: SignalSummary,
    *,
    max_interests: int = 12,
    model: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
    force_heuristic: bool = False,
) -> tuple[list[Interest], str]:
    """Return (interests, method) where method is 'llm' or 'heuristic'."""
    if force_heuristic:
        return _heuristic_interests(summary, max_interests), "heuristic"

    key = api_key or os.environ.get("OPENAI_API_KEY")
    if not key:
        return _heuristic_interests(summary, max_interests), "heuristic"

    try:
        interests = _llm_interests(
            summary,
            max_interests=max_interests,
            model=model or os.environ.get("HRG3000_MODEL", "gpt-4o-mini"),
            api_key=key,
            base_url=base_url or os.environ.get("OPENAI_BASE_URL"),
        )
        if interests:
            return interests, "llm"
    except Exception:
        # Fall back quietly; callers can inspect method.
        pass
    return _heuristic_interests(summary, max_interests), "heuristic"


def _llm_interests(
    summary: SignalSummary,
    *,
    max_interests: int,
    model: str,
    api_key: str,
    base_url: str | None,
) -> list[Interest]:
    from openai import OpenAI

    client_kwargs: dict[str, Any] = {"api_key": api_key}
    if base_url:
        client_kwargs["base_url"] = base_url
    client = OpenAI(**client_kwargs)

    # Minimize payload: drop long snippet tails for the model.
    slim = summary.to_dict()
    slim["sample_snippets"] = slim.get("sample_snippets", [])[:25]

    response = client.chat.completions.create(
        model=model,
        temperature=0.2,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT_API},
            {
                "role": "user",
                "content": user_prompt(json.dumps(slim, ensure_ascii=False), max_interests),
            },
        ],
    )
    content = response.choices[0].message.content or "{}"
    return _parse_interest_json(content, max_interests=max_interests)


def _parse_interest_json(content: str, *, max_interests: int) -> list[Interest]:
    content = content.strip()
    if content.startswith("```"):
        content = re.sub(r"^```(?:json)?\s*", "", content)
        content = re.sub(r"\s*```$", "", content)
    data = json.loads(content)
    raw = data.get("interests", data if isinstance(data, list) else [])
    interests: list[Interest] = []
    for i, item in enumerate(raw[:max_interests]):
        if not isinstance(item, dict) or not item.get("name"):
            continue
        interests.append(
            Interest(
                name=str(item["name"]).strip(),
                confidence=float(item.get("confidence", 0.5)),
                evidence=[str(x) for x in item.get("evidence", [])[:8]],
                related_accounts=[str(x) for x in item.get("related_accounts", [])[:8]],
                plant=str(item.get("plant") or PLANTS[i % len(PLANTS)]),
                notes=(str(item["notes"]) if item.get("notes") else None),
            )
        )
    return interests


def _heuristic_interests(summary: SignalSummary, max_interests: int) -> list[Interest]:
    """Offline interest sketch from weighted user engagement (save > share > like)."""
    candidates: list[tuple[str, float, list[str], list[str]]] = []

    # Cluster top accounts into pseudo-interests by username tokens.
    for row in summary.top_accounts[:20]:
        account = str(row["account"])
        score = float(row["score"])
        label = _humanize_handle(account)
        candidates.append(
            (
                label,
                min(0.9, 0.35 + score / 20.0),
                [f"account:{account}"],
                [account],
            )
        )

    for row in summary.top_terms[:15]:
        term = str(row["term"])
        score = float(row["score"])
        candidates.append(
            (
                term.replace("_", " ").title(),
                min(0.85, 0.3 + score / 25.0),
                [f"term:{term}"],
                [],
            )
        )

    for search in summary.searches[: max_interests]:
        candidates.append((search, 0.45, [f"search:{search}"], []))

    # Merge case-insensitive duplicates.
    merged: dict[str, Interest] = {}
    for name, conf, evidence, accounts in candidates:
        key = name.lower()
        if key in merged:
            existing = merged[key]
            merged[key] = Interest(
                name=existing.name,
                confidence=max(existing.confidence, conf),
                evidence=_uniq(existing.evidence + evidence)[:8],
                related_accounts=_uniq(existing.related_accounts + accounts)[:8],
                plant=existing.plant,
                notes=existing.notes,
            )
        else:
            merged[key] = Interest(
                name=name,
                confidence=round(conf, 3),
                evidence=evidence[:8],
                related_accounts=accounts[:8],
                plant=PLANTS[len(merged) % len(PLANTS)],
                notes="Heuristic sketch (no LLM key). Re-run with OPENAI_API_KEY for richer themes.",
            )

    ranked = sorted(merged.values(), key=lambda i: i.confidence, reverse=True)
    return ranked[:max_interests]


def _humanize_handle(handle: str) -> str:
    handle = handle.lstrip("@")
    parts = re.split(r"[._\d]+", handle)
    parts = [p for p in parts if len(p) > 2]
    if not parts:
        return handle
    return " ".join(p.title() for p in parts[:3])


def _uniq(values: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for value in values:
        key = value.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(value)
    return out

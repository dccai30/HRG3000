from __future__ import annotations

import re
from collections import Counter
from datetime import datetime, timezone

from hrg3000.models import EngagementEvent, SignalSummary

# User-generated engagement only. Priority for topic-content analysis:
# 1) saved  2) reposted / shared  3) liked
KIND_WEIGHT = {
    "save": 3.0,
    "share": 2.0,
    "like": 1.0,
    # Other user actions (not Meta topics): kept below the priority stack.
    "comment": 0.8,
    "search": 0.5,
}

STOPWORDS = {
    "the",
    "a",
    "an",
    "and",
    "or",
    "of",
    "to",
    "in",
    "on",
    "for",
    "with",
    "is",
    "are",
    "this",
    "that",
    "it",
    "my",
    "your",
    "i",
    "me",
    "we",
    "you",
    "at",
    "from",
    "by",
    "be",
    "as",
    "so",
    "if",
    "but",
    "not",
    "no",
    "yes",
    "just",
    "like",
    "love",
    "lol",
    "omg",
    "http",
    "https",
    "www",
    "instagram",
    "com",
    "reel",
    "reels",
    "post",
    "posts",
}


def aggregate(events: list[EngagementEvent], *, top_n: int = 40) -> SignalSummary:
    by_kind = Counter(e.kind for e in events)
    account_scores: Counter[str] = Counter()
    term_scores: Counter[str] = Counter()
    searches: list[str] = []
    snippets: list[str] = []
    timestamps: list[int] = []

    for event in events:
        weight = KIND_WEIGHT.get(event.kind, 0.0)
        if weight <= 0:
            continue
        if event.timestamp is not None:
            timestamps.append(event.timestamp)

        if event.actor:
            account_scores[event.actor.lower()] += weight

        if event.kind == "search" and event.text:
            searches.append(event.text)
            for token in _tokens(event.text):
                term_scores[token] += weight
        elif event.text:
            for token in _tokens(event.text):
                term_scores[token] += weight

        signal = event.signal_text()
        if signal and len(snippets) < 60:
            snippets.append(f"[{event.kind}] {signal[:180]}")

    time_span: dict = {}
    if timestamps:
        earliest = datetime.fromtimestamp(min(timestamps), tz=timezone.utc)
        latest = datetime.fromtimestamp(max(timestamps), tz=timezone.utc)
        time_span = {
            "earliest": earliest.isoformat(),
            "latest": latest.isoformat(),
            "event_count_with_time": len(timestamps),
        }

    return SignalSummary(
        total_events=len(events),
        by_kind=dict(by_kind.most_common()),
        top_accounts=[
            {"account": name, "score": round(score, 2)}
            for name, score in account_scores.most_common(top_n)
        ],
        top_terms=[
            {"term": term, "score": round(score, 2)}
            for term, score in term_scores.most_common(top_n)
        ],
        searches=_unique_preserve(searches)[:top_n],
        sample_snippets=snippets,
        time_span=time_span,
        weight_priority=["save", "share", "like"],
    )


def _tokens(text: str) -> list[str]:
    raw = re.findall(r"[#@]?[A-Za-z][A-Za-z0-9_-]{2,}", text.lower())
    out: list[str] = []
    for token in raw:
        token = token.lstrip("#@")
        if token in STOPWORDS or token.isdigit():
            continue
        out.append(token)
    return out


def _unique_preserve(values: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for value in values:
        key = value.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(value)
    return out

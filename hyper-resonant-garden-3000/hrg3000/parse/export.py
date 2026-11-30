from __future__ import annotations

import json
import re
import zipfile
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

from hrg3000.models import EngagementEvent

# Instagram export paths vary by year/locale. Match by filename, not exact tree.
# Only user-generated engagement — no Meta topics / ads interests / follow graph.
FILE_KIND: list[tuple[str, str]] = [
    ("saved_posts", "save"),
    ("saved_collections", "save"),
    ("reposts", "share"),
    ("reshared", "share"),
    ("shared_posts", "share"),
    ("shared_content", "share"),
    ("liked_posts", "like"),
    ("liked_comments", "like"),
    ("story_likes", "like"),
    ("post_comments", "comment"),
    ("reels_comments", "comment"),
    ("profile_searches", "search"),
    ("word_or_phrase_searches", "search"),
    ("hashtag_searches", "search"),
]

# Under media/, only these engagement sidecars are read (not posts/stories blobs).
_MEDIA_ALLOW = ("reposts", "reshared", "shared_posts", "shared_content")


def load_export(path: str | Path) -> Path:
    """Return a directory root for the export (unzipping if needed)."""
    path = Path(path).expanduser().resolve()
    if not path.exists():
        raise FileNotFoundError(f"Export not found: {path}")

    if path.is_dir():
        return _find_export_root(path)

    if path.suffix.lower() == ".zip":
        dest = path.with_suffix("")
        dest.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(path) as zf:
            zf.extractall(dest)
        return _find_export_root(dest)

    raise ValueError(f"Expected a directory or .zip Instagram export, got: {path}")


def _find_export_root(root: Path) -> Path:
    markers = (
        "your_instagram_activity",
        "connections",
        "logged_information",
        "likes",
        "saved",
    )
    if any((root / m).exists() for m in markers):
        return root
    for child in sorted(root.iterdir()):
        if child.is_dir() and any((child / m).exists() for m in markers):
            return child
    return root


def parse_engagement(root: str | Path) -> list[EngagementEvent]:
    root = Path(root)
    events: list[EngagementEvent] = []
    for json_path in _iter_json_files(root):
        kind = _kind_for_file(json_path.name)
        if not kind:
            continue
        try:
            data = json.loads(json_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            continue
        rel = str(json_path.relative_to(root))
        events.extend(_extract_events(data, kind=kind, source_file=rel))
    return events


def _iter_json_files(root: Path) -> Iterator[Path]:
    for path in root.rglob("*.json"):
        parts_lower = [p.lower() for p in path.parts]
        if "messages" in parts_lower:
            continue
        stem = path.name.lower().removesuffix(".json")
        stem = re.sub(r"_\d+$", "", stem)
        if "media" in parts_lower and not any(a in stem for a in _MEDIA_ALLOW):
            continue
        # Skip Meta ads/topics trees even if a filename somehow matched.
        if "ads_and_topics" in parts_lower or "ads_information" in parts_lower:
            continue
        yield path


def _kind_for_file(name: str) -> str | None:
    stem = name.lower().removesuffix(".json")
    stem = re.sub(r"_\d+$", "", stem)
    for needle, kind in FILE_KIND:
        if needle in stem:
            return kind
    return None


def _extract_events(data: Any, *, kind: str, source_file: str) -> list[EngagementEvent]:
    events: list[EngagementEvent] = []
    for node in _walk_records(data):
        event = _record_to_event(node, kind=kind, source_file=source_file)
        if event is not None:
            events.append(event)
    return events


def _walk_records(data: Any) -> Iterator[dict[str, Any]]:
    """Yield likely record dicts from Instagram's nested / wrapped JSON shapes."""
    if isinstance(data, list):
        for item in data:
            yield from _walk_records(item)
        return

    if not isinstance(data, dict):
        return

    # Newer labelled activity records.
    if "label_values" in data or "string_map_data" in data or "string_list_data" in data:
        yield data
        return

    # Wrapper objects: {"likes_media_likes": [...]} or {"saved_saved_media": [...]}
    for key, value in data.items():
        if isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    yield from _walk_records(item)
        elif isinstance(value, dict):
            yield from _walk_records(value)


def _record_to_event(
    node: dict[str, Any], *, kind: str, source_file: str
) -> EngagementEvent | None:
    actor = _clean(_first_str(node.get("title"), node.get("name")))
    text: str | None = None
    href: str | None = None
    timestamp: int | None = _as_int(node.get("timestamp") or node.get("creation_timestamp"))

    if "label_values" in node:
        labels = _flatten_label_values(node["label_values"])
        href = href or labels.get("url") or labels.get("href")
        text = (
            labels.get("caption")
            or labels.get("comment")
            or labels.get("search")
            or labels.get("title")
            or labels.get("value")
        )
        actor = actor or labels.get("username") or labels.get("name") or labels.get("author")
        timestamp = timestamp or _as_int(labels.get("timestamp"))

    smd = node.get("string_map_data")
    if isinstance(smd, dict):
        for key, payload in smd.items():
            if not isinstance(payload, dict):
                continue
            if payload.get("href") and not href:
                href = str(payload["href"])
            if payload.get("timestamp") is not None and timestamp is None:
                timestamp = _as_int(payload.get("timestamp"))
            value = payload.get("value")
            if value and not text:
                # Prefer non-date map values as text (e.g. search queries).
                if "time" not in key.lower() and "date" not in key.lower():
                    text = _clean(str(value))

    sld = node.get("string_list_data")
    if isinstance(sld, list):
        for payload in sld:
            if not isinstance(payload, dict):
                continue
            if payload.get("href") and not href:
                href = str(payload["href"])
            if payload.get("timestamp") is not None and timestamp is None:
                timestamp = _as_int(payload.get("timestamp"))
            if payload.get("value") and not text:
                text = _clean(str(payload["value"]))

    if not any((actor, text, href)):
        return None

    # Username from Instagram URLs when missing.
    if not actor and href:
        m = re.search(r"instagram\.com/([A-Za-z0-9._]+)/?", href)
        if m and m.group(1) not in {"p", "reel", "reels", "stories", "explore"}:
            actor = m.group(1)

    return EngagementEvent(
        kind=kind,
        timestamp=timestamp,
        actor=_clean(actor),
        text=_clean(text),
        href=href,
        source_file=source_file,
    )


def _flatten_label_values(items: Any) -> dict[str, str]:
    out: dict[str, str] = {}
    if not isinstance(items, list):
        return out

    def walk(nodes: Iterable[Any], parent: str | None = None) -> None:
        for node in nodes:
            if not isinstance(node, dict):
                continue
            label = _normalize_label(node.get("label") or node.get("title") or parent)
            if node.get("href") and label:
                out.setdefault("href", str(node["href"]))
                out.setdefault(label, str(node.get("value") or node["href"]))
            if node.get("value") not in (None, "") and label:
                out.setdefault(label, str(node["value"]))
            if node.get("timestamp_value") is not None and "timestamp" not in out:
                out["timestamp"] = str(node["timestamp_value"])
            for nested_key in ("dict", "vec", "label_values"):
                nested = node.get(nested_key)
                if isinstance(nested, list):
                    walk(nested, parent=label or parent)

    walk(items)
    return out


def _normalize_label(label: Any) -> str | None:
    if label is None:
        return None
    s = str(label).strip().lower()
    if not s:
        return None
    # Locale-tolerant aliases → English keys.
    aliases = {
        "url": "url",
        "lien": "url",
        "caption": "caption",
        "légende": "caption",
        "legende": "caption",
        "comment": "comment",
        "commentaire": "comment",
        "username": "username",
        "nom d'utilisateur": "username",
        "name": "name",
        "nom": "name",
        "owner": "username",
        "propriétaire": "username",
        "proprietaire": "username",
        "author": "username",
        "search": "search",
        "recherche": "search",
        "title": "title",
        "titre": "title",
        "value": "value",
        "hashtags": "hashtags",
    }
    return aliases.get(s, s)


def _first_str(*values: Any) -> str | None:
    for value in values:
        if isinstance(value, str) and value.strip():
            return value
    return None


def _as_int(value: Any) -> int | None:
    if value is None or value == "":
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _clean(value: str | None) -> str | None:
    if value is None:
        return None
    # Instagram exports often store UTF-8 as Latin-1 mojibake.
    fixed = value
    try:
        fixed = value.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        fixed = value
    fixed = fixed.strip()
    return fixed or None

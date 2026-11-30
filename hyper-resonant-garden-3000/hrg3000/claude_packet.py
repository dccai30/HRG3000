from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

from hrg3000.llm.prompts import SYSTEM_PROMPT_CLAUDE, user_prompt_claude
from hrg3000.models import SignalSummary
from hrg3000.parse.export import load_export, parse_engagement
from hrg3000.signals import aggregate


def build_engagement_summary(
    export_path: str | Path, *, top_n: int = 40
) -> tuple[SignalSummary, Path]:
    """Parse export and aggregate — no LLM / no API."""
    root = load_export(export_path)
    events = parse_engagement(root)
    return aggregate(events, top_n=top_n), root


def slim_summary_dict(summary: SignalSummary) -> dict:
    data = summary.to_dict()
    data["sample_snippets"] = data.get("sample_snippets", [])[:40]
    return data


def packet_label(export_path: str | Path) -> str:
    """Short filesystem-safe label from the export zip/folder name."""
    path = Path(export_path)
    stem = path.stem if path.suffix.lower() == ".zip" else path.name
    stem = stem.strip() or "export"
    stem = re.sub(r"[^\w.-]+", "_", stem, flags=re.UNICODE)
    stem = re.sub(r"_+", "_", stem).strip("._")
    return (stem or "export")[:60]


def unique_packet_dir(
    export_path: str | Path,
    parent: str | Path | None = None,
    *,
    when: datetime | None = None,
) -> Path:
    """
    Build a non-overwriting packet folder path.

    Example: claude_packets/claude_packet_mini_export_20261125-123045/
    If parent is set, the unique folder is created under that parent.
    """
    stamp = (when or datetime.now(timezone.utc)).strftime("%Y%m%d-%H%M%S")
    name = f"claude_packet_{packet_label(export_path)}_{stamp}"
    base = Path(parent).expanduser() if parent else Path("claude_packets")
    out = (base / name).resolve()
    # Extremely unlikely collision in the same second — bump suffix.
    if out.exists():
        n = 2
        while True:
            candidate = base / f"{name}_{n}"
            if not candidate.exists():
                out = candidate.resolve()
                break
            n += 1
    return out


def write_claude_packet(
    export_path: str | Path,
    output_dir: str | Path | None = None,
    *,
    max_interests: int = 12,
    unique: bool = True,
) -> Path:
    """
    Write drag-and-drop files for Claude (no API key).

    By default writes a uniquely labelled folder that will not overwrite
    previous packets:

      claude_packets/claude_packet_<export>_<UTC-timestamp>/

    If output_dir is set and unique=True, that path is treated as the parent
    directory for the labelled folder. If unique=False, output_dir is used
    as the exact packet directory (may overwrite).

    Creates:
      HOW_TO_USE.txt
      engagement_summary.json
      prompt.md
      packet.md
    """
    if unique or output_dir is None:
        out = unique_packet_dir(export_path, parent=output_dir)
    else:
        out = Path(output_dir).expanduser().resolve()

    summary, _root = build_engagement_summary(export_path)
    slim = slim_summary_dict(summary)
    summary_json = json.dumps(slim, ensure_ascii=False, indent=2)

    out.mkdir(parents=True, exist_ok=True)

    (out / "engagement_summary.json").write_text(summary_json + "\n", encoding="utf-8")
    (out / "prompt.md").write_text(
        _prompt_markdown(max_interests=max_interests), encoding="utf-8"
    )
    (out / "packet.md").write_text(
        _combined_packet(
            summary_json=summary_json,
            max_interests=max_interests,
            label=packet_label(export_path),
        ),
        encoding="utf-8",
    )
    (out / "HOW_TO_USE.txt").write_text(_how_to_use(out), encoding="utf-8")
    return out


def _prompt_markdown(*, max_interests: int) -> str:
    return f"""# Hyper-REsonant Garden 3000 — Claude prompt

Paste this into Claude, then attach `engagement_summary.json` from the same folder
(or use `packet.md` alone, which already includes the data).

---

{SYSTEM_PROMPT_CLAUDE}

Then use this task:

{user_prompt_claude("(see attached engagement_summary.json)", max_interests)}

When the JSON is attached, use that file’s contents as the engagement summary.
Reply with the human-readable markdown report (table + notes). Do not reply with JSON alone.
"""


def _combined_packet(*, summary_json: str, max_interests: int, label: str) -> str:
    return f"""# Hyper-REsonant Garden 3000 — Claude packet

Packet label: `{label}`

Drag this whole file into Claude (or paste it). No API key required.

---

## Instructions for Claude

{SYSTEM_PROMPT_CLAUDE}

{user_prompt_claude(summary_json, max_interests)}
"""


def _how_to_use(out: Path) -> str:
    return f"""Hyper-REsonant Garden 3000 — Claude drag-and-drop packet
========================================================

Folder: {out}
This folder was generated locally from your Instagram export.
No API key was used. Each run gets a uniquely labelled folder so older packets are kept.

Option A — one file (easiest)
  1. Open Claude (claude.ai or the Claude app).
  2. Drag in:  {out / "packet.md"}
  3. Send. Claude returns a human-readable interest report.

Option B — prompt + data
  1. Open Claude.
  2. Paste the text from:  {out / "prompt.md"}
  3. Attach:  {out / "engagement_summary.json"}
  4. Send.

Weighting used in the summary: saved > shared/reposted > liked.
Meta topics / ads interests / follow graph are not included.

Claude should return a human-readable markdown report (table + notes),
not JSON alone.
"""

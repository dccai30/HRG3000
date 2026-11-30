from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from hrg3000 import __version__
from hrg3000.claude_packet import write_claude_packet
from hrg3000.garden import grow_garden


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hrg3000",
        description=(
            "Hyper-REsonant Garden 3000 — analyse an Instagram GDPR export and "
            "pick out interests from user engagement "
            "(saved > shared/reposted > liked; no Meta topics)."
        ),
    )
    parser.add_argument(
        "export",
        type=Path,
        help="Path to unzipped Instagram export folder or .zip archive",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help=(
            "Output path. With --for-claude: parent directory for a uniquely "
            "labelled packet folder (default: ./claude_packets). "
            "Otherwise: JSON report file (default: stdout)."
        ),
    )
    parser.add_argument(
        "--for-claude",
        action="store_true",
        help=(
            "Write drag-and-drop files for Claude (no API). "
            "Creates a labelled folder that does not overwrite previous packets "
            "(packet.md, prompt.md, engagement_summary.json, HOW_TO_USE.txt)."
        ),
    )
    parser.add_argument(
        "--max-interests",
        type=int,
        default=12,
        help="Maximum interests to extract (default: 12)",
    )
    parser.add_argument(
        "--model",
        default=None,
        help="OpenAI-compatible chat model (default: gpt-4o-mini or $HRG3000_MODEL)",
    )
    parser.add_argument(
        "--heuristic",
        action="store_true",
        help="Skip the LLM and use offline heuristic interest sketch",
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print JSON",
    )
    parser.add_argument(
        "--summary-only",
        action="store_true",
        help="Print a short human-readable summary instead of full JSON",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.for_claude:
        try:
            written = write_claude_packet(
                args.export,
                args.output,  # parent dir; None → ./claude_packets
                max_interests=args.max_interests,
                unique=True,
            )
        except FileNotFoundError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        print(f"Claude packet written to {written}")
        print(f"  Drag this into Claude: {written / 'packet.md'}")
        print(f"  Or see: {written / 'HOW_TO_USE.txt'}")
        return 0

    try:
        report = grow_garden(
            args.export,
            max_interests=args.max_interests,
            model=args.model,
            force_heuristic=args.heuristic,
        )
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.summary_only:
        text = _format_summary(report.to_dict())
        if args.output:
            args.output.write_text(text, encoding="utf-8")
        else:
            print(text)
        return 0

    payload = report.to_dict()
    dumps_kwargs = {"ensure_ascii": False}
    if args.pretty:
        dumps_kwargs.update(indent=2, sort_keys=False)
    text = json.dumps(payload, **dumps_kwargs)

    if args.output:
        args.output.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return 0


def _format_summary(data: dict) -> str:
    lines = [
        data["title"],
        f"method: {data['method']}",
        f"events: {data['summary']['total_events']}",
        f"by kind: {data['summary']['by_kind']}",
        "",
        "interests:",
    ]
    for interest in data["interests"]:
        plant = interest.get("plant") or "?"
        conf = interest.get("confidence", 0)
        lines.append(f"  • {interest['name']}  [{plant}]  conf={conf:.2f}")
        for ev in interest.get("evidence", [])[:3]:
            lines.append(f"      ← {ev}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    raise SystemExit(main())

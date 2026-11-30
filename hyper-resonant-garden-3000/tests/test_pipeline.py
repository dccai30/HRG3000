from __future__ import annotations

import json
from pathlib import Path

from hrg3000.claude_packet import packet_label, unique_packet_dir, write_claude_packet
from hrg3000.garden import grow_garden
from hrg3000.parse.export import load_export, parse_engagement
from hrg3000.signals import KIND_WEIGHT, aggregate

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "samples" / "mini_export"


def test_parse_sample_export_counts():
    root = load_export(SAMPLE)
    events = parse_engagement(root)
    kinds = {e.kind for e in events}
    assert "like" in kinds
    assert "comment" in kinds
    assert "save" in kinds
    assert "share" in kinds
    assert "search" in kinds
    assert "ad_interest" not in kinds
    assert "follow" not in kinds
    assert len(events) >= 12


def test_weight_priority_save_share_like():
    assert KIND_WEIGHT["save"] > KIND_WEIGHT["share"] > KIND_WEIGHT["like"]
    events = parse_engagement(SAMPLE)
    summary = aggregate(events)
    assert summary.weight_priority == ["save", "share", "like"]
    assert not hasattr(summary, "ad_interests") or "ad_interests" not in summary.to_dict()
    assert summary.top_accounts
    # Saved accounts should outrank a single like of the same handle when present.
    scores = {row["account"]: row["score"] for row in summary.top_accounts}
    assert scores.get("kiln_and_clay", 0) >= KIND_WEIGHT["save"]


def test_skips_meta_topics_tree(tmp_path: Path):
    export = tmp_path / "export"
    (export / "logged_information" / "ads_and_topics").mkdir(parents=True)
    (export / "logged_information" / "ads_and_topics" / "ads_interests.json").write_text(
        json.dumps(
            {
                "inferred_data_ig_interest": [
                    {"string_map_data": {"Interest": {"value": "Should Not Appear"}}}
                ]
            }
        ),
        encoding="utf-8",
    )
    (export / "your_instagram_activity" / "likes").mkdir(parents=True)
    (export / "your_instagram_activity" / "likes" / "liked_posts.json").write_text(
        json.dumps(
            {
                "likes_media_likes": [
                    {
                        "title": "real.user.action",
                        "string_list_data": [
                            {
                                "href": "https://www.instagram.com/p/X/",
                                "timestamp": 1710000000,
                            }
                        ],
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    events = parse_engagement(export)
    assert all(e.kind != "ad_interest" for e in events)
    assert any(e.actor == "real.user.action" for e in events)
    summary = aggregate(events)
    blob = json.dumps(summary.to_dict()).lower()
    assert "should not appear" not in blob


def test_claude_packet_files(tmp_path: Path):
    out = write_claude_packet(SAMPLE, tmp_path / "packets", max_interests=8)
    assert out.parent == (tmp_path / "packets").resolve()
    assert out.name.startswith("claude_packet_mini_export_")
    assert (out / "packet.md").is_file()
    assert (out / "prompt.md").is_file()
    assert (out / "engagement_summary.json").is_file()
    assert (out / "HOW_TO_USE.txt").is_file()
    data = json.loads((out / "engagement_summary.json").read_text(encoding="utf-8"))
    assert data["weight_priority"] == ["save", "share", "like"]
    assert "ad_interests" not in data
    packet = (out / "packet.md").read_text(encoding="utf-8")
    assert "saved" in packet.lower() or "save" in packet.lower()
    assert '"top_accounts"' in packet or "top_accounts" in packet
    assert "human-readable" in packet.lower()
    assert "markdown table" in packet.lower() or "| Interest |" in packet


def test_claude_packets_do_not_overwrite(tmp_path: Path):
    first = write_claude_packet(SAMPLE, tmp_path / "packets", max_interests=4)
    second = write_claude_packet(SAMPLE, tmp_path / "packets", max_interests=4)
    assert first != second
    assert first.is_dir() and second.is_dir()
    assert first.name != second.name or (first / "packet.md").read_text() is not None
    # Same-second collision still unique via suffix.
    from datetime import datetime, timezone

    fixed = datetime(2026, 11, 25, 12, 0, 0, tzinfo=timezone.utc)
    a = unique_packet_dir(SAMPLE, tmp_path / "fixed", when=fixed)
    a.mkdir(parents=True)
    b = unique_packet_dir(SAMPLE, tmp_path / "fixed", when=fixed)
    assert a != b
    assert packet_label(SAMPLE) == "mini_export"


def test_heuristic_garden_grows():
    report = grow_garden(SAMPLE, force_heuristic=True, max_interests=8)
    assert report.method == "heuristic"
    assert report.title == "Hyper-REsonant Garden 3000"
    assert report.interests
    names = " ".join(i.name.lower() for i in report.interests)
    assert (
        "trail" in names
        or "running" in names
        or "ceramic" in names
        or "lofi" in names
        or "pottery" in names
        or "kiln" in names
    )
    payload = report.to_dict()
    assert "ad_interests" not in payload.get("summary", {})
    json.dumps(payload)  # serializable

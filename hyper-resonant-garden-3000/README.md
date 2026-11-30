# Hyper-REsonant Garden 3000

Analyse an **Instagram GDPR / Download Your Information** export and use an LLM to pick out the different **interests the user shows through engagement**.

Uses **user-generated** actions only (no Meta topics / ads-interest labels / follow-graph associations).

## Signal priority

When scoring topic content:

1. **Saved** (highest)
2. **Reposted / shared**
3. **Liked** (lowest of the three)

Comments and searches are optional extras if present; they rank below that stack.

## What it does

1. Reads a ZIP or unzipped Instagram JSON export (old `string_map_data` and newer `label_values` shapes).
2. Collects saves, shares/reposts, likes (and comments/searches if available). Skips DMs, media blobs, and Meta ads/topics trees.
3. Aggregates weighted accounts and terms using the priority above.
4. Asks an LLM (OpenAI-compatible) to name distinct interests with evidence and a plant metaphor — or falls back to an offline heuristic sketch.

## Quick start (Claude drag-and-drop — no API)

```bash
cd hyper-resonant-garden-3000
./setup_python.sh

# Build a uniquely labelled packet (won't overwrite earlier runs)
.venv/bin/python -m hrg3000 samples/mini_export --for-claude
# → claude_packets/claude_packet_mini_export_YYYYMMDD-HHMMSS/
```

On this cloud VM, after setup you can also use a local export path if the zip is uploaded into the workspace, e.g.:

```bash
.venv/bin/python -m hrg3000 /workspace/my-instagram-export.zip --for-claude
# optional parent: -o /workspace/claude_packets
```

Then open Claude and **drag in** that folder’s `packet.md` (easiest), or paste `prompt.md` and attach `engagement_summary.json`. See `HOW_TO_USE.txt` in the labelled folder.

Claude is prompted to return a **human-readable** markdown report (interest table + notes), with optional JSON only as an appendix.

## Other modes

```bash
# Offline heuristic sketch (no Claude, no API)
python -m hrg3000 samples/mini_export --heuristic --summary-only

# Later: API-based extraction
export OPENAI_API_KEY=sk-...
python -m hrg3000 ~/Downloads/instagram-*.zip --pretty -o garden.json
```

Optional API env: `OPENAI_BASE_URL`, `HRG3000_MODEL` (default `gpt-4o-mini`).

## CLI

```text
hrg3000 EXPORT --for-claude [-o claude_packets]
hrg3000 EXPORT [--heuristic] [--max-interests N] [--model NAME]
               [--pretty] [--summary-only] [-o garden.json]
```

| Flag | Meaning |
|------|---------|
| `--for-claude` | Write a uniquely labelled Claude packet folder (no API) |
| `--heuristic` | Offline interest sketch (no Claude, no API) |
| `--summary-only` | Human-readable garden instead of JSON |
| `-o` | Parent dir for packets (`--for-claude`) or JSON file |

Packet folders look like `claude_packet_<export-name>_<UTC-timestamp>/` so re-runs never overwrite.

## Output shape

```json
{
  "title": "Hyper-REsonant Garden 3000",
  "method": "llm",
  "interests": [
    {
      "name": "Trail running",
      "confidence": 0.91,
      "evidence": ["account:trail.runner.daily"],
      "related_accounts": ["trail.runner.daily"],
      "plant": "Fern",
      "notes": "..."
    }
  ],
  "summary": {
    "total_events": 42,
    "by_kind": {},
    "weight_priority": ["save", "share", "like"],
    "top_accounts": [],
    "top_terms": []
  }
}
```

## Privacy

- Runs locally; only the aggregated summary (not raw DMs or media) is sent when using an LLM.
- Prefer `--heuristic` for fully offline analysis.
- Do not commit real exports. The `samples/mini_export` tree is synthetic.

## Get your Instagram data

Instagram / Meta → **Accounts Centre** → **Your information and permissions** → **Download your information** → choose **JSON**, include activity as available.

## Develop

```bash
pytest
```

Related reading (technique context, not the product framing): [arXiv:2601.07381](https://arxiv.org/abs/2601.07381).

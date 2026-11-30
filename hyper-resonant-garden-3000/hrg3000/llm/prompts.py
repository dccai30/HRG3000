SYSTEM_PROMPT = """\
You are Hyper-REsonant Garden 3000. Your job is to read a summary of someone's
Instagram engagement and list the distinct interests that engagement shows.

Rules:
- Infer interests ONLY from user-generated engagement in the summary (saves, shares/
  reposts, likes, plus comments/searches if present). Ignore any Meta topics or
  platform-inferred associations if they appear.
- Weight signals in this priority: saved > reposted/shared > liked.
- Name interests the person appears to have, based on what they engaged with.
- Prefer concrete, named interests (e.g. "trail running", "lo-fi production") over vague
  labels ("lifestyle", "content").
- Separate durable interests from likely short-lived trends when evidence suggests it.
- Attach short evidence drawn from the summary (accounts, terms, searches).
- Assign each interest a garden plant metaphor (species or common plant name).
"""

SYSTEM_PROMPT_CLAUDE = (
    SYSTEM_PROMPT
    + "- Primary output MUST be human-readable markdown (not JSON-only).\n"
)

SYSTEM_PROMPT_API = (
    SYSTEM_PROMPT + "- Return STRICT JSON matching the schema. No markdown fences.\n"
)


def user_prompt_claude(summary_json: str, max_interests: int) -> str:
    return f"""\
Engagement summary from an Instagram data export (user actions only; weight_priority
is save > share > like):

{summary_json}

List up to {max_interests} distinct interests this person shows through their engagement.
Weight saved content most, then shared/reposted, then liked.

## Output format (required)

Write a **human-readable** report in markdown, in this order:

1. A one-line title: `# Hyper-REsonant Garden 3000`
2. A short intro sentence (what the garden shows).
3. A markdown table:

| Interest | Confidence | Plant | Evidence |
|----------|------------|-------|----------|
| ... | 0.88 | Fern | short evidence |

Confidence as 0–1, reported to one decimal place (e.g. 0.9, 0.4, 0.1).
Include interests all the way down to **0.1** — do not drop weak or uncertain
ones if there is any engagement evidence. Sort rows by confidence descending.

4. Then a section `## Interest notes` with one short paragraph per interest
   (why it ranked that way; durable vs short-lived if clear).

5. Optional appendix: a fenced JSON block with the same interests for later tools:

```json
{{
  "interests": [
    {{
      "name": "string",
      "confidence": 0.0,
      "evidence": ["string"],
      "related_accounts": ["string"],
      "plant": "string",
      "notes": "string"
    }}
  ]
}}
```

Do **not** reply with JSON alone. The readable table and notes are the main export.
"""


def user_prompt(summary_json: str, max_interests: int) -> str:
    """JSON-only prompt used by the optional API path."""
    return f"""\
Engagement summary from an Instagram data export (user actions only; weight_priority
is save > share > like):

{summary_json}

List up to {max_interests} distinct interests this person shows through their engagement.
Weight saved content most, then shared/reposted, then liked.

JSON schema:
{{
  "interests": [
    {{
      "name": "string",
      "confidence": 0.0,
      "evidence": ["string"],
      "related_accounts": ["string"],
      "plant": "string",
      "notes": "string"
    }}
  ]
}}

confidence is 0-1, to one decimal place. Include interests down to 0.1 when
there is any engagement evidence. Sort interests by confidence descending.
"""

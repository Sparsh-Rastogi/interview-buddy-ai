# Topic question banks (`Topics/questions/`)

Canonical location for SDE interview cues. **Projects** has no JSON — questions come from parsed resume data.

## Schema (v2)

```json
{
  "topic": "Operating Systems",
  "usage_note": "Paraphrase dynamically; LLM-only follow-ups.",
  "objective": {
    "easy": ["cue..."],
    "medium": ["cue..."],
    "hard": ["cue..."]
  },
  "subjective": { "easy": [], "medium": [], "hard": [] },
  "elaborative": { "medium": [], "hard": [] }
}
```

- **objective** — factual, single-answer
- **subjective** — reasoning, trade-offs
- **elaborative** — deep design / walkthrough (no `easy` tier)

## Selection flow

1. **Topic** — Projects / DSA / Core CS weights (sum 100%)
2. **Style** — objective 50% / subjective 25% / elaborative 25% (per-topic overrides in Advanced settings)
3. **Difficulty** — matches onboarding `easy` | `medium` | `hard` (elaborative + easy → uses `medium`)
4. **Cue** — random string from the matching array; LLM paraphrases, never reads verbatim

## Files

| File | Topic key |
|------|-----------|
| `DSA.json` | DSA |
| `OOPS.json` | OOPS |
| `OS.json` | OS |
| `DBMS.json` | DBMS |
| `System_Design.json` | System Design |

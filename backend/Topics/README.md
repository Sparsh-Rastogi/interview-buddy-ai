# Topic question banks

Place one JSON file per topic under `questions/`.

## Format

```json
{
  "topic": "OOPS",
  "display_name": "Object-Oriented Programming",
  "subtopics": [
    {
      "id": "encapsulation",
      "name": "Encapsulation",
      "questions": ["Primary interview question..."],
      "cross_questions": ["Follow-up if answer is weak..."]
    }
  ]
}
```

The SDE interviewer picks a **topic** using user weight sliders, then a random **subtopic** and **seed question**. The LLM cross-examines using `cross_questions` when the candidate scores low.

## Files

| File | Maps from UI |
|------|----------------|
| `Projects.json` | Projects weight |
| `DSA.json` | DSA weight |
| `OS.json`, `OOPS.json`, `DBMS.json`, `System_Design.json` | Core CS (split among selected subtopics) |
| `Subjectivity.json` | Subjectivity weight |

# Workflow Automation Demo

A local, keyless demo that turns incoming text (lead message, support request, or form submission) into structured workflow output: summary, priority, category, suggested tags, and next actions.

![Workflow Automation Demo](screenshots/dashboard.png)

## What it demonstrates
- Rule-based text processing / workflow automation logic (no external AI API required)
- Structured output generation from unstructured input
- Simple, clean UI for demo/portfolio use
- Local run with zero dependencies

## Local run
Open `index.html` directly in a browser, or serve locally:

```bash
python -m http.server 8080
```
Then open `http://127.0.0.1:8080`.

## Notes
- Demo is fully local and keyless.
- Uses deterministic rule-based logic for categorization, priority, and summary extraction.
- No real client data or external services.

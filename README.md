# Workflow Automation Demo

A keyless local automation demo: drop request files into `inbox/`, and the worker automatically processes them into structured outputs (JSON + CSV), moves files to `processed/` or `failed/`, logs activity, and updates a dashboard.

![Workflow Automation Demo](screenshots/dashboard.png)

## Why this is automation (not manual copy-paste)
- **File-drop trigger:** place `.txt` or `.json` files in `inbox/`.
- **Automatic worker:** `worker.py` polls inbox, processes new files, and routes them without manual per-item form filling.
- **Structured outputs:** generates JSON records and appends CSV rows in `reports/`.
- **Audit trail:** writes processing logs to `logs/worker.log`.
- **Failure handling:** invalid files move to `failed/` with error details.

## Project structure
```text
workflow-automation-demo/
  app.py                # Flask dashboard
  worker.py             # inbox automation worker
  processor.py          # rule-based extraction/classification
  requirements.txt
  inbox/                # drop input files here
  processed/            # successfully processed inputs + output json
  failed/               # failed inputs + error json
  reports/
    results.csv         # generated
    results.jsonl       # generated
  logs/
    worker.log          # generated
  templates/index.html
  static/style.css
  static/app.js
```

## Local run
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

### Terminal 1 - start worker (automation)
```bash
python worker.py
```

### Terminal 2 - start dashboard
```bash
python app.py
```
Open `http://127.0.0.1:5002`.

## Try it
Drop a file into `inbox/`, for example `inbox/sample-request.txt`:

```text
Hi, we need a scraper for public product prices. Please deliver CSV and a simple dashboard. Budget is $600 and we need it this week.
```

Or JSON:
```json
{"name":"Acme","email":"hello@acme.example","message":"Need a booking web app with admin dashboard. Budget $1500, deadline next Friday."}
```

The worker will auto-process it within a few seconds.

## Notes
- Keyless and local: no external AI API.
- Rule-based NLP/heuristics for category, priority, tags, summary, and next actions.
- Designed as a portfolio demo of automation/workflow behavior.

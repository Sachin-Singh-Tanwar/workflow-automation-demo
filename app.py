import json
from pathlib import Path
from flask import Flask, jsonify, render_template

BASE = Path(__file__).parent
REPORTS = BASE / 'reports'
LOGS = BASE / 'logs'
INBOX = BASE / 'inbox'
PROCESSED = BASE / 'processed'
FAILED = BASE / 'failed'
RESULTS_JSONL = REPORTS / 'results.jsonl'
LOG_FILE = LOGS / 'worker.log'
for d in [REPORTS, LOGS, INBOX, PROCESSED, FAILED]:
    d.mkdir(exist_ok=True)

app = Flask(__name__)


def read_results(limit=100):
    if not RESULTS_JSONL.exists():
        return []
    lines = RESULTS_JSONL.read_text(encoding='utf-8', errors='replace').splitlines()
    items = []
    for line in reversed(lines[-limit:]):
        try: items.append(json.loads(line))
        except Exception: pass
    return items


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/status')
def status():
    items = read_results(500)
    return jsonify({
        'counts': {
            'inbox': len([p for p in INBOX.iterdir() if p.is_file()]),
            'processed': len([p for p in PROCESSED.glob('*.json')]),
            'failed': len([p for p in FAILED.iterdir() if p.is_file()]),
            'total_results': len(items),
        },
        'items': items[:50],
        'logs': LOG_FILE.read_text(encoding='utf-8', errors='replace').splitlines()[-30:] if LOG_FILE.exists() else [],
    })


if __name__ == '__main__':
    app.run(debug=True, port=5002)

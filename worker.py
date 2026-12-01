import csv, json, time, shutil, traceback
from pathlib import Path
from datetime import datetime, timezone
from processor import process_payload

BASE = Path(__file__).parent
INBOX = BASE / 'inbox'
PROCESSED = BASE / 'processed'
FAILED = BASE / 'failed'
REPORTS = BASE / 'reports'
LOGS = BASE / 'logs'
for d in [INBOX, PROCESSED, FAILED, REPORTS, LOGS]:
    d.mkdir(exist_ok=True)

RESULTS_CSV = REPORTS / 'results.csv'
RESULTS_JSONL = REPORTS / 'results.jsonl'
LOG_FILE = LOGS / 'worker.log'


def log(msg, level='INFO'):
    line = f"{datetime.now(timezone.utc).isoformat()} [{level}] {msg}"
    print(line, flush=True)
    with LOG_FILE.open('a', encoding='utf-8') as f:
        f.write(line + '\n')


def load_payload(path: Path):
    raw = path.read_text(encoding='utf-8', errors='replace').strip()
    if path.suffix.lower() == '.json':
        data = json.loads(raw)
        if isinstance(data, dict):
            return data
        raise ValueError('JSON payload must be an object')
    # treat txt/md/csv-line as plain message
    return {'message': raw, 'name': 'Inbox', 'email': ''}


def append_reports(record):
    is_new = not RESULTS_CSV.exists()
    with RESULTS_CSV.open('a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['id','processed_at','source_file','name','email','category','priority','summary','tags','next_actions'])
        if is_new: w.writeheader()
        row = {**record}
        row['tags'] = '; '.join(record['tags'])
        row['next_actions'] = ' | '.join(record['next_actions'])
        w.writerow({k: row.get(k,'') for k in w.fieldnames})
    with RESULTS_JSONL.open('a', encoding='utf-8') as f:
        f.write(json.dumps(record, ensure_ascii=False) + '\n')


def process_file(path: Path):
    try:
        payload = load_payload(path)
        record = process_payload(payload, source_file=path.name)
        out_json = PROCESSED / f"{path.stem}.{record['id']}.json"
        out_json.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding='utf-8')
        append_reports(record)
        shutil.move(str(path), str(PROCESSED / path.name))
        log(f"Processed {path.name} -> {record['category']} / {record['priority']}")
    except Exception as e:
        err = {'file': path.name, 'error': str(e), 'trace': traceback.format_exc(), 'at': datetime.now(timezone.utc).isoformat()}
        (FAILED / f"{path.stem}.error.json").write_text(json.dumps(err, indent=2, ensure_ascii=False), encoding='utf-8')
        try:
            shutil.move(str(path), str(FAILED / path.name))
        except Exception:
            pass
        log(f"Failed {path.name}: {e}", level='ERROR')


def scan_once():
    files = sorted([p for p in INBOX.iterdir() if p.is_file() and p.suffix.lower() in {'.txt','.json','.md'}])
    for p in files:
        process_file(p)
    return len(files)


if __name__ == '__main__':
    log('Worker started. Watching inbox/ for .txt/.json/.md files')
    try:
        while True:
            n = scan_once()
            time.sleep(2 if n == 0 else 0.5)
    except KeyboardInterrupt:
        log('Worker stopped by user')

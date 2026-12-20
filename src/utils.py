import csv, json, os, re, time
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / 'reports'
REPORTS.mkdir(exist_ok=True)

def read_json(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))

def write_json(path, data):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')

def write_csv(path, rows, fields):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)

def clean_text(value, limit=1200):
    return re.sub(r'\s+', ' ', value or '').strip()[:limit]

def domain_of(url):
    return urlparse(url).netloc.lower().removeprefix('www.')

def polite_sleep(seconds=1.0):
    time.sleep(seconds)

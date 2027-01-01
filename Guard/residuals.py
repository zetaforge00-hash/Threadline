"""Summarize where the first-scan rule still fails, without changing any decisions."""
import csv
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent

def load():
    with (ROOT / 'results.csv').open(newline='') as handle:
        rows = [r for r in csv.DictReader(handle) if r['split'] == 'remaining' and r['policy'] == 'guard']
    for row in rows:
        for k in ('n', 'weak', 'kept', 'remaining'):
            row[k] = int(row[k])
        assert 0 <= row['remaining'] <= min(row['weak'], row['kept'])
        assert row['weak'] - row['remaining'] <= row['n'] - row['kept']
    assert len(rows) == len({r['key'] for r in rows}) == 291
    return rows

def report(rows):
    for scan in sorted({r['scan'] for r in rows}) + ['Pooled']:
        group = [r for r in rows if scan == 'Pooled' or r['scan'] == scan]
        n, weak, kept, rem = (sum(r[k] for r in group) for k in ('n','weak','kept','remaining'))
        print(f"{scan} | {sum(r['weak'] > 0 for r in group)}/{len(group)} gaps initially flagged | "
              f"{sum(r['remaining'] > 0 for r in group)}/{sum(r['kept'] > 0 for r in group)} retained gaps flagged | "
              f"{weak}/{n} to {rem}/{kept} weak points")
    count = Counter()
    for r in rows:
        count[r['key'].split('-')[0]] += r['remaining']
    print('Most residual warnings by mesh', count.most_common(5))
    print('Gaps with residual warnings in descending order')
    for r in sorted(rows,key=lambda r:(-r['remaining'], r['key'])):
        if r['remaining']:
            print(r['scan'], r['key'], r['remaining'], 'of', r['kept'])

if __name__ == '__main__':
    report(load())

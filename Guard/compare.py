"""Rebuild the read-only comparison using the unpacked Threadline Guard study."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


def examples():
    with (ROOT / 'results.csv').open(newline='') as f:
        rows = [r for r in csv.DictReader(f) if r['policy'] == 'guard']
    yield 'Development example', next(r for r in rows if r['key'] == 'B36-01')
    test = [r for r in rows if r['split'] == 'remaining']
    for scan in sorted({r['scan'] for r in test}):
        part = [r for r in test if r['scan'] == scan]
        part.sort(key=lambda r: (int(r['kept']) / int(r['n']), r['key']))
        yield 'Median retention', part[len(part) // 2]
        yield 'Most residual warnings', min(part, key=lambda r: (-int(r['remaining']), r['key']))


def load(directory, label, row):
    key = row['key']
    page = (directory / 'meshes' / (key.split('-')[0] + '.html')).read_text('utf8')
    pos = page.index('const data=') + len('const data=')
    payload = json.JSONDecoder().raw_decode(page[pos:])[0]
    case = next(c for c in payload['cards'] if c['key'] == key)
    with np.load(ROOT / 'evidence' / (key + '.npz'), allow_pickle=False) as e:
        np.testing.assert_array_equal(np.flatnonzero(e['mask']), case['slots'])
        np.testing.assert_array_equal(e['final'], case['flags'])
        kept = e['initial'] == 0
        weak = e['weak']
        np.testing.assert_array_equal(
            [len(kept), kept.sum(), weak.sum(), (kept & weak).sum()],
            [int(row[k]) for k in ('n', 'kept', 'weak', 'remaining')])
        card = {k: case[k] for k in ('key', 'shape', 'origin', 'grid', 'textures',
                                      'slices', 'depth', 'slots', 'flags')}
        card.update(scan=row['scan'], label=label, first=e['initial'].tolist(), weak=weak.tolist())
        return card


def build(directory, output):
    cards = [load(directory, label, row) for label, row in examples()]
    code = (ROOT / 'source' / 'review.in').read_text('utf8')
    draw = code[code.index('async function draw()'):code.index('for(let i=0;i<cards.length;i++)')]
    html = (ROOT / 'compare.in').read_text('utf8')
    data = json.dumps(cards, allow_nan=False, separators=(',', ':')).replace('<', r'\u003c')
    html = html.replace('@@DRAW@@', draw).replace('@@CARDS@@', data)
    with output.open('x', encoding='utf8', newline='\n') as f:
        f.write(html)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('study', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    build(args.study, args.output)

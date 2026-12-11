#!/usr/bin/env python3
"""Gather every job's result into farm/results/RESULTS.md, with a per-shape summary for split (cube) jobs."""
import json, glob, datetime, collections, os
jobs = {j['id']: j for j in json.load(open('farm/jobs.json'))}
rows = [json.load(open(p)) for p in sorted(glob.glob('farm/results/*.json'))]
cur = [r for r in rows if r['id'] in jobs]
order = {'FOUND': 0, 'solver-claimed-but-failed-check': 1, 'impossible': 2, 'undecided': 3}
out = ['# Search farm results', '', f"Updated {datetime.datetime.utcnow():%Y-%m-%d %H:%M} UTC.", '']
shapes = collections.defaultdict(list)
for r in cur:
    j = jobs[r['id']]
    if 'shape' in j: shapes[j['shape']].append(r)
if shapes:
    out += ['## Split shapes (a shape is impossible only if every piece is)', '',
            '| Shape | Pieces | Found | Impossible | Undecided | Verdict |', '| --- | --- | --- | --- | --- | --- |']
    for sh, rs in sorted(shapes.items()):
        total = sum(1 for j in jobs.values() if j.get('shape') == sh)
        c = collections.Counter(r.get('status') for r in rs)
        verdict = 'FOUND' if c['FOUND'] else ('impossible (all pieces)' if c['impossible'] == total else 'open')
        out.append(f"| {sh} | {total} | {c['FOUND']} | {c['impossible']} | {total - c['FOUND'] - c['impossible']} | {verdict} |")
    out.append('')
out += ['## Every job', '', '| Job | Points | Status | Time (s) | Solver |', '| --- | --- | --- | --- | --- |']
for r in sorted(cur, key=lambda r: (order.get(r.get('status'), 9), r['id'])):
    out.append(f"| {r['id']} | {r.get('n','')} | {r.get('status','')} | {r.get('seconds','')} | {r.get('solver','')} |")
os.makedirs('farm/results', exist_ok=True)
open('farm/results/RESULTS.md', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))

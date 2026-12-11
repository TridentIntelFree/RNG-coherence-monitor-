#!/usr/bin/env python3
"""Gather every job's result into farm/results/RESULTS.md."""
import json, glob, os, datetime
jobs = {j['id']: j for j in json.load(open('farm/jobs.json'))}
rows = []
for p in sorted(glob.glob('farm/results/*.json')):
    r = json.load(open(p)); rows.append(r)
order = {'FOUND': 0, 'solver-claimed-but-failed-check': 1, 'impossible': 2, 'undecided': 3}
rows.sort(key=lambda r: (order.get(r.get('status'), 9), r['id']))
out = ['# Search farm results', '', f"Updated {datetime.datetime.utcnow():%Y-%m-%d %H:%M} UTC.", '',
       '| Job | Points | Status | Time (s) | Solver | Note |', '| --- | --- | --- | --- | --- | --- |']
for r in rows:
    out.append(f"| {r['id']} | {r.get('n','')} | {r.get('status','')} | {r.get('seconds','')} | {r.get('solver','')} | {jobs.get(r['id'],{}).get('note','')} |")
open('farm/results/RESULTS.md', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))

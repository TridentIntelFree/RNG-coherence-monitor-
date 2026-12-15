import json, glob, os
here = os.path.dirname(os.path.abspath(__file__))
rs = [json.load(open(f)) for f in glob.glob(os.path.join(here, 'results', '*.json'))]
best = {}
for r in rs:
    if r.get('energy') is None: continue
    if r['N'] not in best or r['energy'] < best[r['N']]['energy']: best[r['N']] = r
lines = ['# Thomson search farm results', '', '| N | best start | our energy | best published | gap | status |', '|---|---|---|---|---|---|']
for n in sorted(best):
    r = best[n]; lines.append(f"| {n} | {r['start']} | {r['energy']:.7f} | {r['best_published']:.7f} | {r['gap_to_best_published']:+.7f} | {r['status']} |")
wins = [r for r in best.values() if r['status'] == 'NEW RECORD']
lines += ['', f'New records: {len(wins)}']
open(os.path.join(here, 'results', 'RESULTS.md'), 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))

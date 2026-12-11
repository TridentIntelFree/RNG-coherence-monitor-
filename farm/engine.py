#!/usr/bin/env python3
"""Search farm engine: block-symmetric colourings of K_n with no monochromatic triangle.

A job describes a shape: `blocks` copies of an abelian group G (given by its moduli) plus `extras` free points.
Inside a block, and between two blocks, an edge's colour depends only on the group difference of its ends
(the "block trick": one decision colours a whole class of edges). Free points get one decision per edge.
The problem becomes a SAT formula; three different solvers race on it and the first answer wins.
A found colouring is re-checked by an independent checker before it is reported.
"""
import itertools, json, sys, time, os, multiprocessing as mp
from pysat.formula import IDPool
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver

def group(moduli):
    els = list(itertools.product(*[range(m) for m in moduli]))
    add = lambda a, b: tuple((x + y) % m for x, y, m in zip(a, b, moduli))
    neg = lambda a: tuple((-x) % m for x, m in zip(a, moduli))
    return els, add, neg

def build(job, use_cap=False, use_order=False):
    k = job.get('colours', 4); nb = job['blocks']; G, add, neg = group(job['group']); m = len(G)
    gi = {g: i for i, g in enumerate(G)}; nex = job['extras']
    V = [(b, i) for b in range(nb) for i in range(m)] + [('x', e) for e in range(nex)]
    n = len(V); pool = IDPool()
    def key(u, v):
        a, b = V[u], V[v]
        if a[0] == 'x' or b[0] == 'x': return ('f', min(u, v), max(u, v))
        (ba, ia), (bb, ib) = a, b
        if ba > bb: (ba, ia), (bb, ib) = (bb, ib), (ba, ia)
        d = gi[add(G[ib], neg(G[ia]))]
        if ba == bb: d = min(d, gi[neg(G[d])])
        return ('b', ba, bb, d)
    E = {}; inc = [[] for _ in range(n)]
    for u in range(n):
        for v in range(u + 1, n):
            kk = key(u, v); E[(u, v)] = kk; inc[u].append(kk); inc[v].append(kk)
    keys = sorted(set(E.values()), key=str)
    X = lambda kk, c: pool.id((kk, c))
    cl = []
    forbid = job.get('forbid')  # forbid[b] = list of colours block b may not use inside itself
    for kk in keys:
        cl.append([X(kk, c) for c in range(k)])
        for c1, c2 in itertools.combinations(range(k), 2): cl.append([-X(kk, c1), -X(kk, c2)])
        if forbid and kk[0] == 'b' and kk[1] == kk[2]:
            for c in forbid[kk[1]]: cl.append([-X(kk, c)])
    tri = set()
    for u, v, w in itertools.combinations(range(n), 3):
        t = frozenset((E[(u, v)], E[(v, w)], E[(u, w)]))
        tri.add(t)
    for t in tri:
        for c in range(k): cl.append(sorted({-X(kk, c) for kk in t}))
    # trick: colour-degree cap. A point's neighbours in one colour must avoid triangles in the other k-1 colours,
    # so there are at most R_{k-1}(3)-1 of them (16 for k=4, 50 for k=5). Repeated literals count multiplicity.
    cap = job.get('degcap', {3: 5, 4: 16, 5: 50, 6: 161}.get(k))
    if cap and use_cap:
        for u in range(n):
            for c in range(k):
                lits = [X(kk, c) for kk in inc[u]]
                enc = CardEnc.atmost(lits=lits, bound=cap, vpool=pool, encoding=EncType.seqcounter)
                cl.extend(enc.clauses)
    # trick: free points are interchangeable, so require their edges to point 0 to be in non-decreasing colour order
    if use_order and nex > 1:
        xs = [u for u in range(n) if V[u][0] == 'x']
        for e, f in zip(xs, xs[1:]):
            ke, kf = key(0, e), key(0, f)
            for c1 in range(k):
                for c2 in range(c1):
                    cl.append([-X(ke, c1), -X(kf, c2)])
    # trick: cube and conquer. Fix the colours of a few edge classes; each of the k^m settings is its own job,
    # and the shape is impossible only if every piece is.
    cube = job.get('cube')
    if cube:
        start = 0 if job.get('forbid') else 1
        ck = [kk for kk in keys if kk[0] == 'b'][start:start + cube['m']]
        idx = cube['index']
        for kk in ck:
            cl.append([X(kk, idx % k)]); idx //= k
    # trick: colours are interchangeable when nothing singles one out, so fix the first class's colour
    if not forbid and job.get('symbreak', True): cl.append([X(keys[0], 0)])
    return n, k, E, X, cl, len(keys), pool.top

def run_solver(name, cl, q):
    try:
        with Solver(name=name.split('+')[0], bootstrap_with=cl) as s:
            r = s.solve(); q.put((name, r, s.get_model() if r else None))
    except Exception as e:
        q.put((name, 'error:' + str(e), None))

def verify(n, k, col):
    """Independent check: rebuilds colour neighbourhoods as bitmasks and looks for any monochromatic triangle."""
    nb = [[0] * n for _ in range(k)]
    for u in range(n):
        for v in range(n):
            if u != v:
                c = col[u][v]
                if not (0 <= c < k) or col[v][u] != c: return False, 'bad entry'
                nb[c][u] |= 1 << v
    for u in range(n):
        for v in range(u + 1, n):
            c = col[u][v]
            if nb[c][u] & nb[c][v]: return False, f'triangle on edge {u}-{v}'
    return True, 'no monochromatic triangle'

def main():
    jobs = json.load(open(os.path.join(os.path.dirname(__file__), 'jobs.json')))
    jid = sys.argv[1]; budget = float(sys.argv[2]) if len(sys.argv) > 2 else 600
    job = next(j for j in jobs if j['id'] == jid)
    os.makedirs('results', exist_ok=True); t0 = time.time()
    # the race: different solvers, with and without the degree cap; first definite answer wins
    entrants = [e + [False] * (3 - len(e)) for e in job.get('entrants', [['cadical195', False, False], ['glucose4', False, True], ['maplechrono', False, False], ['cadical195', True, True]])]
    built = {}
    for _, cap, order in entrants:
        if (cap, order) not in built: built[(cap, order)] = build(job, cap, order)
    n, k, E, X, cl, nclass, nvar = next(iter(built.values()))
    info = dict(id=jid, n=n, colours=k, classes=nclass, clauses=len(cl), build_s=round(time.time() - t0, 1))
    print(json.dumps(info), flush=True)
    q = mp.Queue(); procs = []
    for name, cap, order in entrants:
        tag = name + ('+cap' if cap else '') + ('+order' if order else '')
        p = mp.Process(target=run_solver, args=(tag, built[(cap, order)][4], q)); p.start(); procs.append(p)
    res = None; deadline = time.time() + budget; errors = []
    while time.time() < deadline and any(p.is_alive() for p in procs) or not q.empty():
        try:
            name, r, model = q.get(timeout=5)
            if r is True or r is False: res = (name, r, model); break
            errors.append((name, r))
        except Exception:
            if not any(p.is_alive() for p in procs) and q.empty(): break
    for p in procs: p.terminate()
    info['seconds'] = round(time.time() - t0, 1)
    if res is None: info['status'] = 'undecided'; info['errors'] = errors
    elif res[1] is False: info.update(status='impossible', solver=res[0])
    else:
        b = built[('+cap' in res[0], '+order' in res[0])]; E, X = b[2], b[3]
        mset = set(x for x in res[2] if x > 0)
        col = [[0] * n for _ in range(n)]
        for (u, v), kk in E.items():
            cs = [c for c in range(k) if X(kk, c) in mset]; col[u][v] = col[v][u] = cs[0]
        ok, why = verify(n, k, col)
        info.update(status='FOUND' if ok else 'solver-claimed-but-failed-check', solver=res[0], check=why)
        with open(f'results/{jid}.col', 'w') as f:
            f.write(f'{n} {k}\n' + '\n'.join(' '.join(map(str, r)) for r in col) + '\n')
    json.dump(info, open(f'results/{jid}.json', 'w'), indent=1)
    print(json.dumps(info), flush=True)

if __name__ == '__main__':
    main()

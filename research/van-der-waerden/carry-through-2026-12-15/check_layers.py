"""Structural check of a stacked van der Waerden product (each level: integer q*y + u gets table[c][u], c = colour of y).
A colouring built this way has no monochromatic k-AP if, at every level:
  (a) for each final colour e, the residues u mod q where e can appear contain no k-term progression mod q with d != 0
      (then any progression with q not dividing d is not monochromatic), and
  (b) in each column u, different colours below get different colours (then a progression with q | d, which stays in
      one column, is monochromatic only if the colouring below has one),
and the bottom 2-colour base has none (here: it must equal the leaps-in-bounds verified W(2,k) certificate).
usage: python3 check_layers.py generator.py base_certificate.txt"""
import sys, runpy, subprocess, numpy as np
gen, cert = sys.argv[1], sys.argv[2]
G = runpy.run_path(gen); k = G['K']; levels = G['build_levels'](); bits = G['base_bits']()
ok = True
w2 = ''.join(open(cert).read().split())
same = ''.join(map(str, bits)) == w2
print(f"base: {len(bits)} bits; equals verified certificate {cert.split('/')[-1]}: {same}"); ok &= same

def residue_test(q, R, kk):
    """True if the set R (bool array, length q) contains no kk-term progression mod q with nonzero difference"""
    for d in range(1, q // 2 + 1):
        acc = R.copy()
        for i in range(1, kk): acc &= np.roll(R, -i * d)
        if acc.any(): return False
    return True

def level_check(q, table, kk):
    A = list(table)
    colours = sorted({ch for c in A for ch in table[c]})
    res = True
    for e in colours:
        R = np.zeros(q, bool)
        for c in A:
            row = table[c]
            for u, ch in enumerate(row):
                if ch == e: R[u] = True
        if not residue_test(q, R, kk): res = False
    inj = all(len({table[c][u] for c in A if u < len(table[c])}) == sum(1 for c in A if u < len(table[c])) for u in range(q))
    return res, inj

q0, rows0, tail0 = levels[0]
t0 = {'0': rows0[0], '1': rows0[1], '*': tail0}        # the slack integer is a fresh symbol at the end of column 0
for i, lv in enumerate(levels):
    q, table = (q0, t0) if i == 0 else lv
    res, inj = level_check(q, table, k)
    ctrl, _ = level_check(q, table, k - 1)
    print(f"level {i}: q = {q}, colours below {len(table)} -> {len({ch for r in table.values() for ch in r})}; "
          f"(a) no {k}-AP in any colour's residues: {res}; (b) columns one-to-one: {inj}; control at length {k-1} passes: {ctrl}")
    ok &= res and inj

# the generator's printed colouring must be these tables composed: compose independently, compare with its output
r = {s: rows0[s] for s in (0, 1)}; t = tail0
for q, table in levels[1:]:
    r = {s: ''.join(table[c] for c in r[s]) for s in r}; t = ''.join(table[c] for c in t)
rows = 3
out = subprocess.run([sys.executable, gen, '--prefix', str(rows)], capture_output=True, text=True).stdout.split('\n')
match = all(out[z] == (r[1] if bits[z] else r[0]) for z in range(rows))
n = len(bits) * len(r[0]) + len(t)
print(f"generator output, first {rows} rows, equals the composed tables: {match}"); ok &= match
print(f"length {n:,} integers -> W >= {n + 1:,}   OVERALL: {'PASS' if ok else 'FAIL'}")

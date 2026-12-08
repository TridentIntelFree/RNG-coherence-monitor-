"""Free-twist block via SAT: q = 3m, colour(u) = g(u mod m) + s*(u mod 3) (mod 3), g arbitrary.
Usage: ftsat.py k m s [outdir]  -> FOUND (verified on the full block) / UNSAT (proof: no free-twist block of this shape)"""
import sys, os
from pysat.solvers import Cadical153
k,m,s=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); out=sys.argv[4] if len(sys.argv)>4 else '.'
V=lambda y,v: 3*y+v+1
S=Cadical153(); seen=set()
for y in range(m):
    S.add_clause([V(y,0),V(y,1),V(y,2)])
    for a in range(3):
        for b in range(a+1,3): S.add_clause([-V(y,a),-V(y,b)])
S.add_clause([V(0,0)])                  # colour-shift symmetry
for d in range(1,m):
    for rho in range(3):
        for y0 in range(m):
            for c in range(3):
                cl=tuple(sorted({V((y0+j*d)%m,(c-s*j*rho)%3) for j in range(k)}))
                if cl not in seen: seen.add(cl); S.add_clause(list(cl))
if S.solve():
    mod=set(x for x in S.get_model() if x>0); g=[next(v for v in range(3) if V(y,v) in mod) for y in range(m)]
    q=3*m; col=[(g[u%m]+s*(u%3))%3 for u in range(q)]
    ok=all(len({col[(a+i*dd)%q] for i in range(k)})==3 for dd in range(1,q) for a in range(q))
    fn=os.path.join(out,f"free_twist_k{k}_q{q}.txt"); open(fn,'w').write(''.join(map(str,col))+'\n')
    print(f"FOUND k={k} q={q} m={m} s={s} verified={ok} -> {fn}")
else: print(f"UNSAT k={k} q={3*m} m={m} s={s}")

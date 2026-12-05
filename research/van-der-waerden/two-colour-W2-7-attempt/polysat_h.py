import sys, time, threading
from pysat.solvers import Cadical153 as Glucose4
def orbit_map(q,t):
    # residues grouped into orbits under multiplication by a subgroup of order t (0 is its own orbit)
    import math
    if t<=1: return list(range(q))
    u=next(u for u in range(2,q) if math.gcd(u,q)==1 and pow(u,t,q)==1 and all(pow(u,s,q)!=1 for s in range(1,t)))
    H=[pow(u,i,q) for i in range(t)]; rep=[-1]*q
    for x in range(q):
        if rep[x]<0:
            for g in H: rep[(g*x)%q]=x
    return rep
def solve(q,k,h,secs,t=1):
    rep=orbit_map(q,t)
    V=lambda x,c: rep[x]*h+c+1
    s=Glucose4()
    for x in set(rep):
        s.add_clause([V(x,c) for c in range(h)])
        for c1 in range(h):
            for c2 in range(c1+1,h): s.add_clause([-V(x,c1),-V(x,c2)])
    seen=set()
    for d in range(1,q):
        for a in range(q):
            S=frozenset((a+i*d)%q for i in range(k))
            if S in seen: continue
            seen.add(S)
            for c in range(h): s.add_clause(sorted({V(x,c) for x in S}))
    s.add_clause([V(0,0)])                       # colour symmetry breaking
    t=threading.Timer(secs,lambda: s.interrupt()); t.start(); r=s.solve_limited(expect_interrupt=True); t.cancel()
    if r is None: return 'timeout',None
    if r is False: return 'UNSAT',None
    m=set(l for l in s.get_model() if l>0); return 'SAT',[next(c for c in range(h) if V(x,c) in m) for x in range(q)]
import os; H=int(os.environ.get("H","3"))
k=int(sys.argv[1]); secs=float(sys.argv[3]); T=int(sys.argv[4]) if len(sys.argv)>4 else 1
for q in map(int,sys.argv[2].split(',')):
    t0=time.time(); st,col=solve(q,k,H,secs,T); print(f'k={k} q={q} t={T}: {st} ({time.time()-t0:.0f}s)',flush=True)
    if col: open(f'block_h{H}_k{k}_q{q}_t{T}.txt','w').write(''.join(map(str,col))+'\n')

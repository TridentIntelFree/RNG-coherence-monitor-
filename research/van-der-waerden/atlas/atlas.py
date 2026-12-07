"""Atlas of 3-colour k-polychromatic blocks of Z_q (every k-term AP mod q, d != 0, meets all 3 colours).
No family assumed, no symmetry imposed. For each (k,q): SAT -> block saved; UNSAT -> proof none exists; TIMEOUT.
Usage: atlas.py k qmin qmax secs_per_q outdir"""
import sys, os, time, threading, json
from pysat.solvers import Glucose4
k,qmin,qmax,secs,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
os.makedirs(out,exist_ok=True)
log=open(os.path.join(out,f'atlas_k{k}.jsonl'),'a')
for q in range(qmin,qmax+1):
    V=lambda x,c: 3*x+c+1
    s=Glucose4()
    for x in range(q):
        s.add_clause([V(x,0),V(x,1),V(x,2)])
        for a in range(3):
            for b in range(a+1,3): s.add_clause([-V(x,a),-V(x,b)])
    seen=set()
    for d in range(1,q):
        for a in range(q):
            S=frozenset((a+i*d)%q for i in range(k))
            if S in seen: continue
            seen.add(S)
            for c in range(3): s.add_clause([V(x,c) for x in S])
    s.add_clause([V(0,0)])   # colour symmetry: colour of 0 is 0 wlog
    t0=time.time(); tm=threading.Timer(secs,s.interrupt); tm.start(); r=s.solve_limited(expect_interrupt=True); tm.cancel()
    rec={'k':k,'q':q,'t':round(time.time()-t0,2)}
    if r is True:
        m=set(l for l in s.get_model() if l>0); rec['status']='SAT'; rec['block']=''.join(str(next(c for c in range(3) if V(x,c) in m)) for x in range(q))
    elif r is False: rec['status']='UNSAT'
    else: rec['status']='TIMEOUT'
    log.write(json.dumps(rec)+'\n'); log.flush(); print(k,q,rec['status'],rec['t'],flush=True)
    s.delete()

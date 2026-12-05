import sys
from symsat import units_of_order, build
lo,hi=int(sys.argv[1]),int(sys.argv[2]); ks=[int(x) for x in sys.argv[3].split(',')]
for m in range(lo,hi+1):
    for k in ks:
        seen=set()
        for u in units_of_order(m,k):
            H=frozenset(pow(u,i,m) for i in range(k))
            if H in seen: continue
            seen.add(H); orb,reps,trip=build(m,k,u)
            if orb is not None: print(f'm={m} k={k} u={u} orbits={len(reps)} triples={len(trip)}',flush=True)

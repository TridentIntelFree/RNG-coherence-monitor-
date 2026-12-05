# Find a symmetric AP-free colouring of length 2m with r colours (Heule-style), via orbit tabu search.
import sys, subprocess, math
from symsat import units_of_order, build
m, r = int(sys.argv[1]), int(sys.argv[2]); ks=[int(x) for x in sys.argv[3].split(',')]; secs=sys.argv[4]
for k in ks:
    seen=set()
    for u in units_of_order(m,k):
        H=frozenset(pow(u,i,m) for i in range(k))
        if H in seen: continue
        seen.add(H); orb,reps,trip=build(m,k,u)
        if orb is None: continue
        with open('st_inst.txt','w') as f:
            f.write(f"{m} {len(reps)} {len(trip)}\n"+' '.join(map(str,orb))+'\n'+''.join(f"{a} {b} {c}\n" for a,b,c in trip))
        out=subprocess.run(['./orbls','st_inst.txt',str(r),secs,'1',f'start_r{r}_m{m}.cert'],capture_output=True,text=True).stdout.strip()
        print(f"k={k} u={u} orbits={len(reps)}: {out}",flush=True)
        if out.startswith('SOLVED'): sys.exit(0)

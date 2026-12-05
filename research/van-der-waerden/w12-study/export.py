import sys
from symsat import build
m,k,u=map(int,sys.argv[1:4]); orb,reps,trip=build(m,k,u)
with open(sys.argv[4],'w') as f:
    f.write(f"{m} {len(reps)} {len(trip)}\n"); f.write(' '.join(map(str,orb))+'\n')
    for t in trip: f.write(f"{t[0]} {t[1]} {t[2]}\n")

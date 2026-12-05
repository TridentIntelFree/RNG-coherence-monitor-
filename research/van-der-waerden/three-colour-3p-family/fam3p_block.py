import sys
p,c,c0,a0=map(int,sys.argv[1:5]); q=3*p
fs=[r for r in range(2,p) if (p-1)%r==0 and all(r%s for s in range(2,r))]
g=next(g for g in range(2,p) if all(pow(g,(p-1)//r,p)!=1 for r in fs))
I={pow(g,j,p):j%3 for j in range(p-1)}
m=[((a0+c0*(u%3)) if u%p==0 else (I[u%p]+c*(u%3)))%3 for u in range(q)]
open(f'fam_q{q}.txt','w').write(''.join(map(str,m))+'\n')

"""CEGAR for general twisted blocks h: Z_e x Z_M -> Z_3, g: Z_M -> Z_3.  Usage: hcegar.py k p M e [iters]"""
import sys, subprocess
from pysat.solvers import Cadical153
k,p,M,e=map(int,sys.argv[1:5]); iters=int(sys.argv[5]) if len(sys.argv)>5 else 300
assert (p-1)%e==0
def primroot(p):
    n=p-1; fs=[]; i=2; m=n
    while i*i<=m:
        if m%i==0:
            fs.append(i)
            while m%i==0: m//=i
        i+=1
    if m>1: fs.append(m)
    g=2
    while any(pow(g,n//f,p)==1 for f in fs): g+=1
    return g
g0=primroot(p); I=[0]*p; x=1
for j in range(p-1): I[x]=j%e; x=x*g0%p
H=lambda i,r,v: 1+3*(i*M+r)+v; G=lambda r,v: 1+3*e*M+3*r+v
s=Cadical153()
lits=[[H(i,r,v) for v in range(3)] for i in range(e) for r in range(M)]+[[G(r,v) for v in range(3)] for r in range(M)]
for L in lits:
    s.add_clause(L)
    for a in range(3):
        for b in range(a+1,3): s.add_clause([-L[a],-L[b]])
s.add_clause([H(0,0,0)])
seen=set()
for it in range(iters):
    if not s.solve(): print(f"NONE k={k} p={p} M={M} e={e} q={M*p} ({it} rounds)"); sys.exit()
    mod=set(l for l in s.get_model() if l>0)
    h=[next(v for v in range(3) if H(i,r,v) in mod) for i in range(e) for r in range(M)]
    g=[next(v for v in range(3) if G(r,v) in mod) for r in range(M)]
    out=subprocess.run(['./hcheck',str(k),str(p),str(M),str(e)]+list(map(str,h+g))+['80'],capture_output=True,text=True).stdout.split('\n')
    if 'OK' in out: print(f"FOUND k={k} p={p} M={M} e={e} q={M*p} h={h} g={g}"); sys.exit()
    for line in out:
        t=line.split()
        if not t or t[0] not in ('W','C'): continue
        for c in range(3):
            cl=set()
            if t[0]=='W':
                S,r0,rho,b=map(int,t[1:]); y=b; r=r0
                for j in range(k):
                    cl.add(G(r,c) if y==0 else H((I[y]+S)%e,r,c)); y=(y+1)%p; r=(r+rho)%M
            else:
                tt,r0,rho=map(int,t[1:]); r=r0
                for j in range(k):
                    cl.add(G(r,c) if tt==e else H(tt,r,c)); r=(r+rho)%M
            fc=frozenset(cl)
            if fc not in seen: seen.add(fc); s.add_clause(sorted(fc))
print(f"GAVEUP k={k} p={p} M={M} e={e}")

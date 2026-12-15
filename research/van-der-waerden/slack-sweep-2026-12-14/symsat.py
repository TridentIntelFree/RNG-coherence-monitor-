import sys,math,time
from pysat.solvers import Glucose4
k,c,q0,q1,budget=map(int,sys.argv[1:6]); minord=int(sys.argv[6]) if len(sys.argv)>6 else 3
def order(h,q):
    x,o=h%q,1
    while x!=1: x=x*h%q;o+=1
    return o
for q in range(q0,q1+1):
    spf=next(p for p in range(2,q+1) if q%p==0)
    if spf<c: continue
    units=[h for h in range(2,q) if math.gcd(h,q)==1]
    tried=set()
    for h in units:
        o=order(h,q)
        if o<minord: continue
        H=frozenset(pow(h,i,q) for i in range(o))
        if H in tried: continue
        tried.add(H)
        orb={};nv=0
        for x in range(q):
            if x in orb: continue
            for y in H: orb[x*y%q]=nv
            nv+=1
        V=lambda o_,j: o_*c+j+1
        cl=[]
        for o_ in range(nv):
            cl.append([V(o_,j) for j in range(c)])
            for j in range(c):
                for jj in range(j+1,c): cl.append([-V(o_,j),-V(o_,jj)])
        seen=set()
        for d in range(1,q):
            for u in range(q):
                S=frozenset(orb[(u+i*d)%q] for i in range(k))
                if S in seen: continue
                seen.add(S)
                for j in range(c): cl.append([V(x,j) for x in S])
        s=Glucose4(bootstrap_with=cl); s.conf_budget(budget)
        r=s.solve_limited()
        if r:
            m=s.get_model(); col=[next(j for j in range(c) if m[orb[u]*c+j]>0) for u in range(q)]
            open(f'sym_k{k}_c{c}_q{q}.txt','w').write(''.join(map(str,col)))
            print('SAT',k,c,q,'h=',h,'ord',o,flush=True); s.delete(); break
        print(q,'h',h,'ord',o,'nv',nv,{False:'UNSAT',None:'?'}[r],flush=True)
        s.delete()

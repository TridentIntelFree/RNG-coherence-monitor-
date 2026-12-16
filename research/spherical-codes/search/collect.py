# gather every HIT/NEAR into full point sets: starts/N_idx.txt ; update eff.txt with ours and live table
import re,glob,os,sys,math,urllib.request,numpy as np
from an import R
def rows():
    for fn in glob.glob('run_*.txt'):
        for l in open(fn):
            if l[:3] not in('HIT','NEA') or ' x=' not in l or not l.endswith('\n'): continue
            N,m,k=[int(re.search(q+r'=(\d+)',l)[1]) for q in('N','m','k')]
            a=[int(t) for t in re.search(r' a=([\d,]+)',l)[1].strip(',').split(',')]
            x=np.array(l.split(' x=')[1].split(),float)
            if x.size!=4*k: continue
            x=x.reshape(k,4);x/=np.linalg.norm(x,axis=1)[:,None]
            t=2*np.pi*np.arange(m)/m;A,B=x[:,0]+1j*x[:,1],x[:,2]+1j*x[:,3]
            u=np.exp(1j*a[0]*t)[:,None]*A;w=np.exp(1j*a[1]*t)[:,None]*B
            yield N,np.stack([u.real,u.imag,w.real,w.imag],-1).reshape(-1,4)
    for f in glob.glob('final/4_*.txt')+glob.glob('relout/*.txt'):
        X=np.loadtxt(f,delimiter=',');yield len(X),X
def mc(X): return (X@X.T-9*np.eye(len(X))).max()
if __name__=='__main__':
    t=urllib.request.urlopen('https://spherical-codes.org/plain',timeout=60).read().decode(); open('live.txt','w').write(t)
    v=[9.]*1025
    for l in t.splitlines():
        p=l.split(',')
        if p[0] in'34' and int(p[1])<1025: v[int(p[1])]=min(v[int(p[1])],float(p[2]))
    for n in range(1023,0,-1): v[n]=min(v[n],v[n+1])
    S={}
    for N,X in rows(): S.setdefault(N,[]).append((mc(X),X))
    os.system('rm -rf starts;mkdir starts'); o=v[:]
    with open('starts/list.txt','w') as L:
        for N in sorted(S):
            q=sorted(S[N],key=lambda z:z[0]); kept=[]
            for c,X in q:
                if c<v[N]+5e-4 and all(abs(c-z)>1e-7 for z in kept) and len(kept)<4:
                    f=f'starts/{N}_{len(kept)}.txt';np.savetxt(f,X,fmt='%.17g');kept.append(c);L.write(f'{f} {N}\n')
            o[N]=min(o[N],q[0][0])
    for n in range(1023,0,-1): o[n]=min(o[n],o[n+1])
    open('live1.txt','w').write(' '.join('%.12f'%x for x in v)); open('tgt.txt','w').write(' '.join('%.13f'%x for x in o))
    print('cells beating live table:',sum(o[n]<v[n]-1e-11 for n in range(9,1025)),'starts',sum(1 for _ in open('starts/list.txt')))

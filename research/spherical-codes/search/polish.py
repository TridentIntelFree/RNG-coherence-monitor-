import re,sys,time,glob,numpy as np,scipy.sparse as sp
from scipy.optimize import linprog
from multiprocessing import Pool
from an import R
def mc(X): return (X@X.T-9*np.eye(len(X))).max()
def tab(N): return min((r[2],r[1],r[4][:22]) for r in R if r[0]<=4 and r[1]>=N)
def polish(X,T=100):
    N,d=X.shape; D=3e-3; best=mc(X); t0=time.time(); small=0
    while time.time()-t0<T and D>1e-14:
        B=np.linalg.svd(X[:,None,:])[2][:,1:,:]  # tangent bases N x3x4
        Gm=X@X.T; i,j=np.where(np.triu(Gm,1)>best-max(4*D,1e-9)); M=len(i)
        a=np.einsum('nkc,nc->nk',B[i],X[j]); b=np.einsum('nkc,nc->nk',B[j],X[i]); r=np.arange(M)
        rows=np.concatenate([np.repeat(r,3),np.repeat(r,3),r]); cols=np.concatenate([(3*i[:,None]+np.arange(3)).ravel(),(3*j[:,None]+np.arange(3)).ravel(),np.full(M,3*N)])
        # scaled: u = D*v, t = best + D*s
        A=sp.csr_matrix((np.concatenate([a.ravel(),b.ravel(),-np.ones(M)]),(rows,cols)),shape=(M,3*N+1)); c=np.zeros(3*N+1);c[-1]=1
        s=linprog(c,A_ub=A,b_ub=(best-Gm[i,j])/D,bounds=[(-1,1)]*(3*N)+[(None,None)],method='highs-ipm',options=dict(time_limit=40))
        if s.x is None: D/=4; continue
        Y=X+D*np.einsum('nk,nkc->nc',s.x[:-1].reshape(N,3),B); Y/=np.linalg.norm(Y,axis=1)[:,None]; m=mc(Y)
        if m<best-1e-16:
            g=best-m; X,best=Y,m; D=D if g>0.3*D*abs(s.fun) else D/3
            if g<1e-15: small+=1
            if small>3: break
        else: D/=4
    return X,best
def job(a):
    N,X=a; s=mc(X); Y,c=polish(X); np.savetxt(f'final/4_{N}.txt',Y,delimiter=',',fmt='%.17g')
    Z=np.array([[float(t) for t in l.split(',')] for l in open(f'final/4_{N}.txt')]); Z/=np.linalg.norm(Z,axis=1)[:,None]
    return N,s,mc(Z),len(Z)
if __name__=='__main__':
    B={}
    for f in glob.glob('codes/4_*.txt'):
        X=np.loadtxt(f,delimiter=',');B[len(X)]=X
    for l in open('prod_1.txt'):
        if l.startswith('HIT') and ' P=' in l and l.endswith('\n'):
            N=int(re.search(r'N=(\d+)',l)[1]); v=np.array(l.split(' P=')[1].split(),float)
            if v.size!=4*N: continue
            X=v.reshape(N,4); X/=np.linalg.norm(X,axis=1)[:,None]
            if N not in B or mc(X)<mc(B[N]): B[N]=X
    cov=set();n=0
    with Pool(2) as p:
        for N,s,c,L in p.imap_unordered(job,sorted(B.items())):
            t=tab(N); ok=c<t[0]-1e-11; n+=ok
            if ok:
                q=N
                while q>8 and tab(q)[0]>c+1e-12: cov.add(q); q-=1
            g=np.degrees(np.arccos(c)-np.arccos(t[0]))
            print(N,f'start={s:.13f} final={c:.13f} table={t[0]:.12f} {t[2]} gain={g:.5f}','BEATS' if ok else 'NO',flush=True)
    print('records',n,'cells covered incl. smaller N',len(cov),sorted(cov))

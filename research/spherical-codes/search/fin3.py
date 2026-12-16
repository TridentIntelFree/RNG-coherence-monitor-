import numpy as np,sys
from multiprocessing import Pool
from collect import rows,mc
import polish as P
def j(a):
    N,c,X=a;Y,k=P.polish(X,42);np.savetxt(f'final2/4_{N}.txt',Y,delimiter=',',fmt='%.17g');return N,c,k
if __name__=='__main__':
    v=[float(t) for t in open('live1.txt').read().split()];S={}
    for N,X in rows():
        c=mc(X)
        if N not in S or c<S[N][0]: S[N]=(c,X)
    T=[];low=9
    for N in sorted(S,reverse=True):
        c,X=S[N]
        if c<v[N]-1e-9 and c<low-1e-12: T.append((N,c,X));low=c
    print(len(T),'codes',[t[0] for t in T],flush=True)
    with Pool(2) as p:
        for N,c,k in p.imap_unordered(j,T): print(N,f'{c:.13f} -> {k:.13f}',flush=True)

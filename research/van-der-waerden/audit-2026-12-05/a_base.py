import sys, numpy as np
k=int(sys.argv[1]); P=int(sys.argv[2]); mode=sys.argv[3]
sq=np.zeros(P,dtype=bool); x=np.arange(1,P,dtype=np.int64); sq[(x*x)%P]=True
n=(k-1)*P+1; i=np.arange(n,dtype=np.int64); r=i%P
beta=np.where(r==0,(i//P)&1,(~sq[r]).astype(np.int64)).astype(np.uint8)
if mode=='brute':
    bad=0
    for d in range(1,(n-1)//(k-1)+1):
        L=n-(k-1)*d; e=np.ones(L,dtype=bool)
        for j in range(1,k): e&=beta[j*d:j*d+L]==beta[:L]
        bad+=int(e.sum())
    print(f'k={k} P={P}: brute force over all progressions in length {n:,}: {bad} monochromatic')
else:
    q=np.where(np.arange(P)==0,2,(~sq).astype(np.int64))       # 2 marks zero
    ext=np.concatenate([q,q[:k]]); bad=0
    W=np.lib.stride_tricks.sliding_window_view(ext,k)[:P]
    nz=W!=2; v=np.where(nz,W,-1)
    mx=np.where(nz,W,0).max(1); mn=np.where(nz,W,1).min(1)
    print(f'k={k} P={P}: windows with constant QNR bits on nonzero terms: {int((mx==mn).sum())} (length {n:,})')

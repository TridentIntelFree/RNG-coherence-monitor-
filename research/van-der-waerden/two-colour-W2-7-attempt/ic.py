import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
q=617; x=np.arange(q)
qr=np.zeros(q,bool); qr[(x[1:]**2)%q]=True
leg=np.where(qr,0,1); leg[0]=0
sat=np.array([int(c) for c in open('block_h2_k7_q617_t4.txt').read().strip()])
rnd=np.random.default_rng(1).integers(0,2,q)
def ic_add(c): return np.array([np.mean(c==np.roll(c,-s)) for s in range(1,q)])
def ic_mul(c): return np.array([np.mean(c[1:]==c[(x[1:]*g)%q]) for g in range(2,q)])
def cover(c,k=7):   # how many terms each AP needs to see both colours
    L=[]
    for d in range(1,q):
        for a in range(q):
            seen=set();j=0
            while len(seen)<2 and j<q: seen.add(c[(a+j*d)%q]); j+=1
            L.append(j)
    return np.array(L)
fig,axs=plt.subplots(3,3,figsize=(14,9))
for i,(name,c) in enumerate([('Record block: Legendre mod 617',leg),('Our SAT block, size 617 (t=4)',sat),('Random colouring (control)',rnd)]):
    a=ic_add(c); m=ic_mul(c); L=cover(c)
    axs[0,i].plot(range(1,q),a,lw=0.6,color='#2E6FD8'); axs[0,i].set_ylim(0.3,0.7); axs[0,i].axhline(0.5,color='#999',lw=0.5)
    axs[0,i].set_title(f'{name}\nadditive IC (shift s): mean {a.mean():.3f}, spread {a.std():.3f}',fontsize=9,loc='left')
    axs[1,i].plot(range(2,q),m,lw=0.6,color='#E8890C'); axs[1,i].set_ylim(-0.05,1.05)
    axs[1,i].set_title(f'multiplicative IC (x vs g·x): values hit 0 or 1: {np.mean((m<0.02)|(m>0.98)):.0%}',fontsize=9,loc='left')
    v,n=np.unique(L,return_counts=True); axs[2,i].bar(v,n,color='#1A9E77')
    axs[2,i].set_title(f'terms needed to see both colours: max {L.max()} (must be <= 7)',fontsize=9,loc='left')
    print(name,'addIC mean %.4f std %.4f'%(a.mean(),a.std()),'| mulIC exact 0/1 share %.3f'%np.mean((m<0.02)|(m>0.98)),'| max cover',L.max(),'| tight(=7):',int((L==7).sum()))
plt.tight_layout(); plt.savefig('ic_617.png',dpi=100)

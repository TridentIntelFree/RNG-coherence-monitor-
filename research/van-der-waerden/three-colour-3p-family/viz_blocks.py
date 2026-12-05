import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from math import gcd
C3 = ListedColormap(['#2E6FD8', '#E8890C', '#1A9E77'])
def load(f): return np.array([int(x) for x in open(f).read().strip()])
def primroot(p):
    fs=[r for r in range(2,p) if (p-1)%r==0 and all(r%s for s in range(2,r))]
    return next(g for g in range(2,p) if all(pow(g,(p-1)//r,p)!=1 for r in fs))
def cover(m):
    q=len(m); L=np.zeros((q-1,q),int)
    for d in range(1,q):
        for a in range(q):
            seen=set(); j=0
            while len(seen)<3: seen.add(m[(a+j*d)%q]); j+=1
            L[d-1,a]=j
    return L
B = [('Kim q=97, k=9 (cubic)', 'kim97.txt', 9), ('Ours q=109, k=10 (12 classes)', 'block_k10_q109_t9.txt', 10),
     ('Ours q=111=3x37, k=10 (non-prime)', 'block_k10_q111_t3.txt', 10)]
fig = plt.figure(figsize=(15, 10.5), facecolor='white')
for i,(name,f,k) in enumerate(B):
    m=load(f); q=len(m)
    # row 1: structural layout
    ax=fig.add_subplot(3,3,1+i)
    if q in (97,109):
        g=primroot(q); order=[pow(g,j,q) for j in range(q-1)]
        e = 3 if q==97 else 12
        grid=np.array([m[x] for x in order]).reshape(-1,e).T     # rows = dlog mod e
        ax.imshow(grid,cmap=C3,aspect='auto',vmin=0,vmax=2,interpolation='nearest')
        ax.set_ylabel(f'dlog mod {e}'); ax.set_xlabel('dlog div e  (0 is set aside)')
    else:
        g=primroot(37); order=[pow(g,j,37) for j in range(36)]
        grid=np.array([[m[next(u for u in range(q) if u%3==r and u%37==x)] for x in [0]+order] for r in range(3)])
        ax.imshow(grid,cmap=C3,aspect='auto',vmin=0,vmax=2,interpolation='nearest')
        ax.set_ylabel('u mod 3'); ax.set_xlabel('u mod 37: 0, then by dlog base %d'%g)
    ax.set_title(name,fontsize=11,loc='left')
    # row 2: slack map
    L=cover(m); ax=fig.add_subplot(3,3,4+i)
    im=ax.imshow(L,cmap='Blues',aspect='auto',vmin=3,vmax=k,interpolation='nearest')
    tight=(L==k).sum()
    ax.set_title(f'terms needed to see all 3 colours  (tight = {k}: {tight} of {L.size})',fontsize=9.5,loc='left')
    ax.set_xlabel('start a'); ax.set_ylabel('difference d')
    # row 3: histogram of needed terms
    ax=fig.add_subplot(3,3,7+i)
    vals,cnt=np.unique(L,return_counts=True)
    ax.bar(vals,cnt,color='#2E6FD8',width=0.8); ax.set_xticks(range(3,k+1))
    ax.set_xlabel('terms needed'); ax.set_ylabel('progressions'); ax.spines[['top','right']].set_visible(False)
    print(name, 'tight', tight, 'hist', dict(zip(vals.tolist(),cnt.tolist())))
fig.suptitle('Polychromatic blocks: colour pattern (top), slack map (middle), slack histogram (bottom)',fontsize=13,x=0.01,ha='left')
plt.tight_layout(); plt.savefig('blocks_viz.png',dpi=110)

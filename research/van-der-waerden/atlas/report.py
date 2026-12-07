"""Summarise atlas results: map of (k,q) status, classification of every block found, pictures of anomalies.
Usage: report.py outdir"""
import sys, os, json, glob, math, itertools
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; import numpy as np
out=sys.argv[1]; recs={}
for f in glob.glob(os.path.join(out,'atlas_k*.jsonl')):
    for l in open(f):
        r=json.loads(l); recs[(r['k'],r['q'])]=r          # later lines win
BG,INK="#f4e8cf","#3a2e22"; C3=["#3d6fa6","#c8642d","#3b9a8e"]
plt.rcParams.update({"font.family":"DejaVu Serif","text.color":INK})
def factor(n):
    f=[];d=2
    while d*d<=n:
        while n%d==0: f.append(d); n//=d
        d+=1
    if n>1: f.append(n)
    return f
def symgroup(c,q):
    G=[]
    for a in range(1,q):
        if math.gcd(a,q)!=1: continue
        pi={}; ok=True
        for u in range(q):
            x,y=c[u],c[a*u%q]
            if pi.setdefault(x,y)!=y: ok=False; break
        if ok and len(set(pi.values()))==len(pi): G.append(a)
    return G
import subprocess
HERE=os.path.dirname(os.path.abspath(__file__))
def isprime(n): return n>1 and all(n%i for i in range(2,int(n**0.5)+1))
def explain(k,q):
    # q = M*p, p prime, colour = h(dlog mod e, u mod M): covers Rabung/Kim power-residue blocks, Kim grouping, our 3p twist
    for p in sorted({x for x in factor(q) if isprime(x)},reverse=True):
        M=q//p
        if M%p==0: continue
        for e in [x for x in (1,2,3,4,6) if (p-1)%x==0 and x<p-1]:
            r=subprocess.run(['python3',os.path.join(HERE,'hcegar.py'),str(k),str(p),str(M),str(e),'120'],cwd=HERE,capture_output=True,text=True,timeout=600).stdout
            if r.startswith('FOUND'): return f'family: M={M}, p={p}, index mod {e}'
    if q<=20: return 'tiny (q<=20)'
    return None
rows=[]
for (k,q),r in sorted(recs.items()):
    if r['status']!='SAT': continue
    c=[int(x) for x in r['block']]; G=symgroup(c,q); U=sum(1 for a in range(1,q) if math.gcd(a,q)==1)
    f=factor(q); prime=len(f)==1
    typ=explain(k,q)
    anomaly = typ is None
    if typ is None: typ='not explained by twisted power-residue families'
    rows.append(dict(k=k,q=q,factors='·'.join(map(str,f)),sym=len(G),units=U,type=typ,anomaly=anomaly,block=r['block']))
json.dump(rows,open(os.path.join(out,'classified.json'),'w'),indent=1)
# summary text
with open(os.path.join(out,'SUMMARY.md'),'w') as S:
    S.write("# Polychromatic block atlas (3 colours)\n\nEvery k-term AP of Z_q (d != 0) must meet all 3 colours. No family or symmetry imposed in the search.\n\n")
    ks=sorted(set(k for k,q in recs))
    for k in ks:
        sat=[q for (kk,q),r in sorted(recs.items()) if kk==k and r['status']=='SAT']
        to=[q for (kk,q),r in sorted(recs.items()) if kk==k and r['status']=='TIMEOUT']
        qs=[q for (kk,q) in recs if kk==k]
        S.write(f"## k = {k}  (q {min(qs)}..{max(qs)})\n- blocks exist at q = {sat}\n- undecided (timeout): {to}\n\n")
    S.write("## Every block found\n\n| k | q | factors | symmetry |G| / units | type | anomaly |\n|---|---|---|---|---|---|\n")
    for r in rows: S.write(f"| {r['k']} | {r['q']} | {r['factors']} | {r['sym']}/{r['units']} | {r['type']} | {'**YES**' if r['anomaly'] else ''} |\n")
# map picture
ks=sorted(set(k for k,q in recs)); Q=max(q for k,q in recs)
M=np.full((len(ks),Q+1),np.nan)
for (k,q),r in recs.items(): M[ks.index(k),q]={'UNSAT':0,'TIMEOUT':1,'SAT':2}[r['status']]
fig,ax=plt.subplots(figsize=(16,1+0.6*len(ks)),facecolor=BG); ax.set_facecolor(BG)
from matplotlib.colors import ListedColormap
ax.imshow(M,aspect='auto',cmap=ListedColormap(["#e6d6b6","#a8977a","#c8642d"]),vmin=0,vmax=2,interpolation='nearest')
ax.set_yticks(range(len(ks))); ax.set_yticklabels([f"k={k}" for k in ks]); ax.set_xlabel("block size q")
for rr in rows: ax.text(rr['q'],ks.index(rr['k']),'*' if rr['anomaly'] else '',ha='center',va='center',fontsize=9,color=INK)
ax.set_title("Atlas: orange = block exists · grey = undecided · pale = proved impossible · * = not explained by a known family",loc='left')
fig.tight_layout(); fig.savefig(os.path.join(out,'atlas_map.png'),facecolor=BG); plt.close(fig)
# anomaly pictures
an=[r for r in rows if r['anomaly']]
if an:
    n=len(an); cols=4; R=math.ceil(n/cols)
    fig=plt.figure(figsize=(16,4.2*R+1),facecolor=BG); fig.suptitle("Anomalies: blocks no known family explains",fontsize=18,weight='bold')
    for i,r in enumerate(an):
        ax=fig.add_subplot(R,cols,i+1); ax.set_facecolor(BG); q=r['q']; c=[int(x) for x in r['block']]
        f=factor(q); a=f[0]**f.count(f[0]); b=q//a
        if b==1: a,b=1,q
        if b>1 and a>1 and math.gcd(a,b)==1:
            img=np.zeros((a,b,3))
            for u in range(q): img[u%a,u%b]=matplotlib.colors.to_rgb(C3[c[u]])
            ax.set_ylabel(f"u mod {a}"); ax.set_xlabel(f"u mod {b}")
        else:
            w=math.ceil(math.sqrt(q)); img=np.ones((math.ceil(q/w),w,3))*np.array(matplotlib.colors.to_rgb(BG))
            for u in range(q): img[u//w,u%w]=matplotlib.colors.to_rgb(C3[c[u]])
        ax.imshow(img,interpolation='nearest',aspect='auto'); ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"k={r['k']}  q={q}={r['factors']}\nsymmetry {r['sym']}/{r['units']} · {r['type']}",fontsize=11)
    fig.tight_layout(rect=[0,0,1,0.96]); fig.savefig(os.path.join(out,'anomalies.png'),facecolor=BG); plt.close(fig)
print(open(os.path.join(out,'SUMMARY.md')).read()[:3000])

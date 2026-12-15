import sys,numpy as np
from scipy.spatial import ConvexHull
P=np.loadtxt(sys.argv[1]); hull=ConvexHull(P)
edges=set()
for s in hull.simplices:
    for a,b in ((s[0],s[1]),(s[1],s[2]),(s[0],s[2])): edges.add((min(a,b),max(a,b)))
mid=np.array([(P[a]+P[b]) for a,b in edges]); mid/=np.linalg.norm(mid,axis=1)[:,None]
Q=np.vstack([P,mid]); np.savetxt(sys.argv[2],Q,fmt='%.17g'); print(len(P),'->',len(Q))

# fresh audit checker: colouring string -> number of colours, length, count of monochromatic 3-APs
import sys, numpy as np, hashlib
for f in sys.argv[1:]:
    raw=open(f,'rb').read().strip(); s=np.frombuffer(raw,dtype=np.uint8); N=len(s)
    cols=len(set(s.tolist())); bad=0
    for d in range(1,(N-1)//2+1):
        L=N-2*d; bad+=int(np.count_nonzero((s[:L]==s[d:d+L])&(s[:L]==s[2*d:2*d+L])))
    print(f'{f.split("/")[-1]}: length {N}, colours {cols}, monochromatic 3-APs {bad}, sha256 {hashlib.sha256(raw).hexdigest()[:16]}')

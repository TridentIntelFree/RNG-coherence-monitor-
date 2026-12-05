# second, independent checker: set-based, different algorithm
import sys
s=''.join(ch for ch in open(sys.argv[1]).read() if ch.isalpha())
n=len(s); byc={}
for i,ch in enumerate(s): byc.setdefault(ch,[]).append(i)
bad=0
for ch,pos in byc.items():
    S=set(pos)
    for i in range(len(pos)):
        for j in range(i+1,len(pos)):
            if 2*pos[j]-pos[i] in S: bad+=1
print('length',n,'colors',len(byc),'monochromatic 3-APs',bad)

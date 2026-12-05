# Independent check: every k-term progression mod q (d != 0) meets every colour.
import sys
s=open(sys.argv[1]).read().strip(); q=len(s); k=int(sys.argv[2]); cols=set(s); bad=0
for d in range(1,q):
    for a in range(q):
        if set(s[(a+i*d)%q] for i in range(k))!=cols: bad+=1
print('q',q,'k',k,'colours',len(cols),'progressions missing a colour:',bad)

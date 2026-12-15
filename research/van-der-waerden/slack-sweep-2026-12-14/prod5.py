import sys
sys.path.insert(0,'/home/claude/leaps-in-bounds/scripts/certificates/families'); sys.path.insert(0,'/home/claude/leaps-in-bounds/scripts')
base=open('b.txt').read().strip()
q=11
# quintic class: dlog base 2 mod 5 (2 is a primitive root mod 11)
dl={pow(2,i,11):i for i in range(10)}
cls=[0]+[dl[u]%5 for u in range(1,11)]
out=[]
for y,b in enumerate(base):
    for u in range(q):
        j=cls[u]; rest=[e for e in range(5) if e!=j]
        out.append(str(rest[int(b)]))
s=''.join(out); open('prod5.txt','w').write(s); print(len(s))

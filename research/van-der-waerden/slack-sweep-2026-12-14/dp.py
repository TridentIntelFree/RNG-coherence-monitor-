import json,re,math
n0={tuple(map(int,k.split('-'))):v for k,v in json.load(open('/tmp/n.json')).items()}
blocks={}
for line in open('res.txt'):
    k,c,a,b=map(int,re.findall(r'=(\d+)',line)[:4])
    if b: blocks.setdefault(k,[]).append((c,a,b,'pow'))
for k in range(3,12):
    for p in (2,3,5,7,11):
        if p<=k: blocks[k].append((p,p-1,p,'blank'))
blocks[10].append((3,2,111,'3p'))
R=10
for k in range(3,12):
    n={1:(k-1,'base')}
    for t in range(2,R+1):
        if (t,k) in n0: n[t]=(n0[(t,k)],'table')
    changed=True
    while changed:
        changed=False
        for t in list(n):
            for c,a,q,typ in blocks[k]:
                r=-(-c*t//a)
                if r<=R:
                    v=q*n[t][0]
                    if r not in n or v>n[r][0]:
                        n[r]=(v,f'{typ} q={q} c{c}a{a} from t={t}'); changed=True
        # monotone
    for r in range(2,R+1):
        cur=n0.get((r,k))
        v,how=n.get(r,(0,''))
        flag='  <<< BEATS' if cur and v>cur else ''
        print(k,r,cur,v,how,flag)

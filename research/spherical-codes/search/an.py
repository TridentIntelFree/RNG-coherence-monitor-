import re,html,collections
h=open('index.html').read()
R=[]
for m in re.finditer(r'<tr id="(\d+)-(\d+)"><td>\d+</td><td>(.*?)</td><td><a[^>]*>([\d.\-]+)</a></td><td>(.*?)</td></tr>',h,re.S):
    d,n=int(m[1]),int(m[2]); ref=html.unescape(re.sub('<[^>]*>','',re.sub('<math>.*?</math>','',m[5],flags=re.S))).strip()
    R.append((d,n,float(m[4]),'∗' in html.unescape(m[3]),ref))
if __name__=='__main__':
    print(len(R)); c=collections.Counter(r[4][:90] for r in R); 
    for k,v in c.most_common(30): print(v,k)
    print('flag',sum('optimiz' in r[4].lower() for r in R))
    by=collections.defaultdict(collections.Counter)
    for r in R: by[r[0]][r[4][:22]]+=1
    for d in by: print(d,sum(by[d].values()),by[d].most_common(5))

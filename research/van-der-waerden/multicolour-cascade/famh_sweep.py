import subprocess, sys
q4={9:13,10:29,11:61,12:61,13:61,14:229,15:229,16:1301,17:1301,18:1301,19:1301,20:2789,21:2789,22:4021,23:11093,24:11093,25:18149,26:20873,27:27917,28:37049}
q5={9:7,16:61,17:61,18:211,19:211,20:631,21:631,22:631,23:701,24:701,25:701,26:2011,27:3121,28:3121}
q6={9:7,10:7,11:11,12:13,13:13,14:19,15:19,16:43,17:43,18:43,19:67,20:67,21:151,22:151,23:283,24:283,25:397,26:1447,27:1447,28:1447}
h=int(sys.argv[1]); ms=list(map(int,sys.argv[2].split(','))); K=dict(q4=q4,q5=q5,q6=q6)['q%d'%h]
for k in range(9,29):
    kim=K.get(k)
    for m in ms:
        pmax=max(200,(kim or 200)*2//m+50)
        try: out=subprocess.run(['./famh',str(h),str(m),str(k),'2',str(pmax)],capture_output=True,text=True,timeout=240).stdout
        except subprocess.TimeoutExpired as e: out=(e.stdout or b'').decode() if isinstance(e.stdout,bytes) else (e.stdout or '')
        lines=[l for l in out.splitlines() if l.startswith('h=') and ' q=' in l]
        best=int(lines[-1].split('q=')[1].split()[0]) if lines else 0
        tag='BEATS KIM' if kim and best>kim else ''
        print(f'h={h} k={k:2d} m={m}: best twisted q = {best:>7}   Kim q_{h} = {kim}   {tag}',flush=True)

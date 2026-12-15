"""Thomson search farm job: one size N, one starting idea, 4 parallel seeds of the ouroboric cycle.
   start=record : begin from the Cambridge record layout
   start=nested : nesting - best small layout of M dots, every triangle split in four (4M-6 dots), extra dots removed
Usage: python engine.py <job-id> <seconds>"""
import sys, os, json, math, subprocess, random, numpy as np
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = os.path.join(here, 'src')
jid, secs = sys.argv[1], float(sys.argv[2])
job = next(j for j in json.load(open(os.path.join(here, 'jobs.json'))) if j['id'] == jid)
N = job['N']; rec = json.load(open(os.path.join(here, 'records.json')))[str(N)]
os.makedirs('work', exist_ok=True); os.makedirs('results', exist_ok=True)
for prog in ('cycle', 'gen', 'eval'):
    if not os.path.exists(f'work/{prog}'):
        if prog == 'eval':
            open('work/eval.c', 'w').write('#include "th.h"\nint main(int c,char**v){double*x;int n=readpts(v[1],&x);double E=lbfgs(n,x,5000,1e-9);'
                'FILE*f=fopen(v[2],"w");for(int i=0;i<n;i++)fprintf(f,"%.17g %.17g %.17g\\n",x[3*i],x[3*i+1],x[3*i+2]);fclose(f);printf("%.7f\\n",E);}')
            subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', f'-I{src}', '-o', 'work/eval', 'work/eval.c', '-lm'], check=True)
        else:
            subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-o', f'work/{prog}', f'{src}/{prog}.c', '-lm'], check=True)

def exact_energy(P):
    P = np.asarray(P, dtype=np.float64); P = P / np.linalg.norm(P, axis=1)[:, None]
    terms = []
    for i in range(len(P) - 1):
        d = np.sqrt(((P[i + 1:] - P[i]) ** 2).sum(1)); terms.extend((1.0 / d).tolist())
    return math.fsum(terms)

if job['start'] == 'record':
    start = os.path.join(here, 'db', f'p{N}.dat'); budget = secs
else:
    M = math.ceil((N + 6) / 4)
    subprocess.run(['work/gen', str(M), '60', '1', 'work/small.dat'], check=True)
    subprocess.run(['python3', f'{src}/subdiv.py', 'work/small.dat', 'work/big.dat'], check=True)
    P = np.loadtxt('work/big.dat')
    while len(P) > N:   # remove the dot with the highest energy share
        D = np.sqrt(((P[:, None, :] - P[None, :, :]) ** 2).sum(2)); np.fill_diagonal(D, np.inf)
        P = np.delete(P, int(np.argmax((1 / D).sum(1))), axis=0)
    np.savetxt('work/nested_raw.dat', P, fmt='%.17g')
    subprocess.run(['work/eval', 'work/nested_raw.dat', 'work/nested.dat'], check=True)
    start = 'work/nested.dat'; budget = secs - 300

def run(seed):
    out = f'work/best_{seed}.dat'
    r = subprocess.run(['work/cycle', start, str(budget), str(seed), out], capture_output=True, text=True)
    return seed, out, r.stdout, r.stderr
with ThreadPoolExecutor(4) as ex:
    runs = list(ex.map(run, [random.randrange(10**6) + s for s in range(4)]))
cands = [start] + [o for _, o, _, _ in runs if os.path.exists(o)]
best = min(((exact_energy(np.loadtxt(c)), c) for c in cands))
E, f = best
res = {"id": jid, "N": N, "start": job['start'], "energy": round(E, 7),
       "cambridge": rec['cambridge'], "best_published": rec['best_published'],
       "gap_to_best_published": round(E - rec['best_published'], 7),
       "status": "NEW RECORD" if E < rec['best_published'] - 1e-6 else "no record",
       "log_tail": [r[3].strip().split('\n')[-1] for r in runs]}
if res['status'] == 'NEW RECORD':
    np.savetxt(f'results/{jid}.dat', np.loadtxt(f), fmt='%.17g')
json.dump(res, open(f'results/{jid}.json', 'w'), indent=1)
print(json.dumps(res))

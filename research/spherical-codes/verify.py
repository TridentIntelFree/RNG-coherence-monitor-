"""Recheck every code in dim4/ against the live table at spherical-codes.org, in integer arithmetic.
Usage: python3 verify.py [saved_table.txt]   (no packages needed)"""
import glob, math, os, sys, urllib.request
from fractions import Fraction as F
here = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) > 1: text = open(sys.argv[1]).read()
else: text = urllib.request.urlopen("https://spherical-codes.org/plain", timeout=60).read().decode()
T = {}
for l in text.splitlines():
    p = l.split(",")
    if p[0] in ("3", "4"): T[int(p[0]), int(p[1])] = F(p[2])
for f in sorted(glob.glob(os.path.join(here, "dim4", "4_*.txt"))):
    X = [[int(F(t) * 10**18) for t in l.split(",")] for l in open(f)]
    N = len(X); assert all(len(x) == 4 for x in X)
    nr = [sum(a * a for a in x) for x in X]; best = 0
    for i in range(N):
        for j in range(i):
            s = sum(a * b for a, b in zip(X[i], X[j]))
            if s > 0: best = max(best, s * s * 10**30 // (nr[i] * nr[j]))
    up = math.ceil(F(math.isqrt(best) + 1, 10**15) * 10**12)
    t = min(v for (d, n), v in T.items() if n >= N)
    print(N, f"ours 0.{up:012d}  table {float(t):.12f}", "BEATS" if F(up, 10**12) < t else "does not beat")

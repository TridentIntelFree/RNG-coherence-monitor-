"""Hales-Jewett lower bounds from our van der Waerden bounds.
If W(r,t) > N then HJ(t,r) >= floor((N-1)/(t-1)) + 1   (Mouhib, arXiv:2611.22205, eq. (1)).
Proof: colour x in [t]^n (coordinates 0..t-1) by the colour of sum(x) in a colouring of {0..N-1} with no monochromatic
t-term progression. A combinatorial line with m >= 1 active coordinates has coordinate sums s, s+m, ..., s+(t-1)m: a
t-term progression, so it is not monochromatic. Sums lie in [0, n(t-1)], so n(t-1) <= N-1 suffices: HJ(t,r) > n.
The script also self-checks the map on small cases by brute force."""
import itertools
def hj(N,t): return (N-1)//(t-1)+1
ours = {(11,3):1207,(13,3):2392,(14,3):2539,(15,3):2782,(17,3):3654,
        (3,10):11485614,(3,17):773497340367,(3,26):31598500452164952,(3,27):129115808571510693}
# brute-force sanity check of the reduction: W(2,3)=9 (colouring of 8 numbers), gives HJ(3,2) >= 4
col8=[0,0,1,1,0,0,1,1]; t=3; n=(8-1)//(t-1)
assert all(not(col8[a]==col8[a+d]==col8[a+2*d]) for d in range(1,4) for a in range(8-2*d))
lines=0
for x in itertools.product(range(t+1),repeat=n):         # value t marks an active coordinate
    if t not in x: continue
    cols={col8[sum(v if v!=t else s for v in x)] for s in range(t)}; lines+=1
    assert len(cols)>1
print(f'reduction self-check: all {lines:,} combinatorial lines in [3]^{n} non-monochromatic')
for (r,t),N in ours.items(): print(f'W({r},{t}) > {N:,}  =>  HJ({t},{r}) >= {hj(N,t):,}')

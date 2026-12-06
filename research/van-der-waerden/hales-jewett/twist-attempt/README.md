# Twisted generalised-Rabung colourings for Hales–Jewett: negative result (6 Dec 2026)

**No record.** This records what we tried so nobody has to repeat it.

Mouhib's generalised-Rabung construction (arXiv:2611.22205) colours a word of [t]^n by the r-th power-residue class of its
weighted letter-sum mod a prime p. Lines whose number k of active coordinates is a multiple of p break it, so every
bound in his Table 1 is HJ(t,r) ≥ p + 1.

**Idea:** work mod M = m·p and add a twist f(level mod m) to the colour (as in our twisted 3p van der Waerden blocks),
with a separate map h for levels divisible by p. Lines then only break when M | k, so a valid certificate would give
HJ(t,r) ≥ m·p. `twhj.c` states and checks the exact finite condition: (A) every combination of k mod p ≠ 0 and
k mod m (including 0), all base levels and residue shifts; (B) k ≡ 0 mod p.

**Calibration:** with m = 1 it reproduces Mouhib's limit for HJ(4,2) (p = 13 works, no prime 17–40 does).

**Result:** no certificate for HJ(4,2), HJ(4,3), HJ(5,2), HJ(6,2) or HJ(4,4) with m = 2, 3, 4 over every prime that
could beat his bound (`sweep_log.txt`; some m = 4, 5 runs timed out at 150 s, so those are not fully excluded).
Diagnosis at HJ(4,3), p = 163, Mouhib's S = {0,1,20,21}: the only twist passing (A) gives all letters the same residue
mod m, which fails (B); the best genuine twist fails 27 of 1,956 cases of (A). Making k ≡ 0 mod p lines safe forces
the letters into different classes mod m, which breaks ordinary lines.

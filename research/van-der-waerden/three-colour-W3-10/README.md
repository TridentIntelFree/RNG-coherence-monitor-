# W(3,10) > 11,278,666

> **Superseded the same day** by W(3,10) > 11,485,614 (block of size 111 = 3 × 37); see `../three-colour-3p-family/`.
> This certificate is still valid.

A 3-colouring of {0, …, 11,278,665} with no monochromatic 10-term arithmetic progression.
The previous best published bound was W(3,10) > 10,036,978 (S. Kim, arXiv:2610.32000, 22 Oct 2026),
which a 17 Nov 2026 paper (arXiv:2611.22205) still cites as current. The new bound is about 12% higher.

Found 5 December 2026 by John Bowen Horton (Jay), with Claude (Anthropic) doing the search and verification.

## How it is built

Kim's Theorem 2.1 (palette form, r = 3, s = 2): if a 3-colouring m of Z_q is *k-polychromatic*
(every k-term progression mod q with nonzero difference meets all three colours), and β is a
2-colouring of {0, …, n−1} with no monochromatic k-AP, then

    χ(q·t + u) = (m(u) + 1 + β(t)) mod 3

has no monochromatic k-AP on {0, …, qn−1}. So W(3,k) > q·n.

* **Block (new):** q = 109, k = 10, in `block_q109_k10.txt`. Kim used q = 97 for both k = 9 and k = 10.
* **Base (Kim's / Legendre):** p = 11497, n = 9p + 1 = 103,474, β(i) = [i is a quadratic non-residue mod p]
  for p ∤ i, and β(jp) = j mod 2.
* **Product:** 109 × 103,474 = 11,278,666.

### The block

The block's colour depends only on the discrete logarithm of u modulo **12**: twelve multiplicative classes of
Z_109^× grouped into three colours. **Correction (5 Dec 2026):** an earlier version of this note said Kim only used
one class per colour. That was wrong: Kim's Section 3 also tried grouping six classes into three colours (e = 6 → h = 3)
and reports that such groupings never beat the plain power-residue blocks. Our block uses e = 12.

## How it was found

Exact SAT search (`block_search.py`, CaDiCaL via PySAT) for k-polychromatic 3-colourings of Z_q,
with the colouring forced to be invariant under multiplication by a subgroup of order t of Z_q^×.
That cuts the variables by a factor of t and turns hours of search into seconds:

| Case | Plain SAT (no symmetry) | With invariance |
|---|---|---|
| k = 9, q = 97 (Kim's block size) | no answer after 240 s | found in under 1 s (t = 4, 8, 16) |
| k = 10, q = 109 (new) | no answer after 150 s | found within 20 s (t = 9) |

Negative results from the same search (each UNSAT is a proof for that symmetry class):
* k = 9: no block invariant under any tested subgroup for q = 101, 103 (t = 2, 6), 107, 109, 113.
* k = 10: for prime q from 110 to 400, every case with large t is UNSAT; small t did not finish in 12 s
  (`search_log_k10.txt`). Larger k = 10 blocks are not ruled out.

## Verification

1. `verify.py W_3_10_len11278666.txt 109 10` reads **only** the certificate and checks:
   each residue class mod 109 uses exactly two colours; the missing colours form a block in which
   all 11,772 progressions mod 109 hit all three colours; all residue classes encode the same base
   sequence; and that base has no monochromatic 10-AP (all 594,774,301 base progressions checked).
   The docstring gives the two-case proof that these checks imply the bound. Runs in ~30 s.
   Controls: the same file fails at k = 9, and fails after flipping a single symbol.
2. `build_base_and_check.c` rebuilds the base from scratch and checks it exhaustively (4 s).
3. `direct_scan.c` checks progressions **directly on the 11,278,666-long string**, with no use of the
   theorem: every gap divisible by 109, then every gap from 1 upward. See results below.

Certificate: `W_3_10_len11278666.txt.gz` (gunzip; 11,278,666 digits 0/1/2, no newline),
SHA-256 of the unzipped file:
`b5f588678dafec30c47f18c30e720b1f6f79a01bb26612dae44ac7e542663bf2`

### Direct scan results (5 Dec 2026, 2 cores, 30 min)

* every gap divisible by 109 (all 11,497 such gaps): 64,830,398,809 progressions, 0 monochromatic
* every other gap from 1 to 178,000: 1,847,914,497,363 progressions, 0 monochromatic
* **total: 1,912,744,896,172 progressions checked directly, none monochromatic**, about 27% of all
  ~7.07 trillion 10-term progressions in the range. The rest are covered by the proof in `verify.py`.

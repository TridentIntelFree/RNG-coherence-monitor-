# W(2,7): an attempt that did not beat the record (5 Dec 2026)

**Negative result.** The best known bound W(2,7) > 3703 (Rabung and Lotts) still stands. This folder records what we
tried, so nobody has to repeat it.

## The target

3703 = 6 × 617 + 1. The record colouring is a 2-colouring of Z_617 by quadratic residues (Legendre symbol) in which
every 7-term progression mod 617 meets both colours, stretched to length 6·617 + 1. In Kim's language
(arXiv:2610.32000) it is a 7-polychromatic 2-colouring of Z_617. **Any 7-polychromatic 2-colouring of Z_q with
q ≥ 618, prime or not, would beat the record** (W(2,7) > 6q).

## What we did

1. **Prime residue blocks:** the Legendre colouring is 7-polychromatic at p = 617 and fails at every prime from 619 to
   769 (`legcheck.c`). 617 is the limit for this kind of block.
2. **Symmetric SAT** (`polysat_h.py`, H=2; blocks invariant under a multiplier subgroup of order t), every size
   q = 618–720, up to five symmetry orders each: 396 cases, **385 UNSAT within 60 s**, 11 undecided
   (`symmetric_sat_log_q618_720.txt`). Long runs then proved q = 619 (t = 6, 315 s) and q = 643 (t = 6, 402 s) UNSAT;
   q = 653 (t = 4) and 659 (t = 7) stayed undecided after 560 s.
   **Still open:** 653 t=4, 659 t=7, 677 t=4, 691 t=6, 695 t=4, 703 t=9, 703 t=6, 709 t=6, 709 t=4.
3. **Twisted residue families** (`fam2.c`): q = m·p, colour = F[(dlog(y) mod e + s·r) mod e] with r = u mod m,
   e ∈ {2,4,6}, m ≤ 8, all F, s and zero-column maps: **476,576 candidates for q = 618–900, none valid.** A wider run
   (e up to 12, m ≤ 16, q up to 1500) ran 500 s without a hit (progress not logged).
4. **Calibration:** asked for q = 617, the symmetric SAT search returned a valid block in 43 s, and it has exactly the
   same statistics as Rabung's (`sat_block_q617.txt`). At this size the block appears to be essentially unique.

## Index of coincidence (`ic.py`, `ic_617.png`)

Jay's suggestion: measure how often two positions a fixed distance apart share a colour.

| | additive IC: mean | spread over all shifts | multiplicative IC exactly 0 or 1 | runs needing all 7 terms |
|---|---|---|---|---|
| Rabung's 617 block | 0.4992 | **0.0016** | 100% | 3696 |
| our SAT 617 block | 0.4992 | **0.0016** | 100% | 3696 |
| random colouring | 0.4992 | 0.0200 | 0% | (fails: some runs need 22) |

The record block is about 12× flatter than random at every shift, and its colour depends only on the multiplicative
class. That near-perfect balance is the signature of a valid block, and it leaves almost no slack, which is why the
block method stalls at 617.

## Reading

A win on W(2,7) probably needs a colouring that is not a stretched cyclic block at all. Two-colour bounds at longer
lengths (k = 10–27) are younger and less searched, and would also raise the W(3,k) bounds as better bases.

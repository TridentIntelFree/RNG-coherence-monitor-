# Twisted cubic blocks: new bounds for W(3,10), W(3,17), W(3,26), W(3,27)

John Bowen Horton (Jay), with Claude (Anthropic) doing the search, computation and verification. 5 December 2026.

Published: **doi:10.5281/zenodo.24872105** (Zenodo, 5 Dec 2026).

| | new bound | previous best (Kim, arXiv:2610.32000) | gain |
|---|---|---|---|
| W(3,10) | **> 11,485,614** | > 10,036,978 | 1.14× |
| W(3,17) | **> 773,497,340,367** | > 322,418,152,373 | 2.40× |
| W(3,26) | **> 31,598,500,452,164,952** | > 30,639,564,694,458,152 | 1.03× |
| W(3,27) | **> 129,115,808,571,510,693** | > 125,953,055,019,377,007 | 1.03× |

The W(3,10) bound replaces our earlier W(3,10) > 11,278,666 (`../three-colour-W3-10/`), found the same morning.
Literature sweep on 5 Dec 2026 (arXiv, Zenodo, MathWorld, Hexagon): nothing newer than Kim's table at these four lengths.

## The construction

Kim's Theorem 2.1 (r = 3, s = 2): a *k-polychromatic* 3-colouring m of Z_q (every k-term progression mod q with
nonzero difference meets all 3 colours) times a 2-colouring of length n with no monochromatic k-AP gives
W(3,k) > q·n. Kim's blocks are power-residue colourings of Z_q for a **prime** q. Ours have size **q = 3p**:

> p prime, p ≡ 1 (mod 3), I(y) = (discrete log of y mod p) mod 3. For u in Z_3p:
> m(u) = (I(u mod p) + (u mod 3)) mod 3 if p ∤ u, and m(u) = u mod 3 if p | u.

A cubic-residue colouring mod p, **twisted by u mod 3**. Kim's paper does not combine a residue character mod p
with u mod 3 (his only composite modulus is 2p, for two colours).

| k | p | block q = 3p | Legendre base prime P, n = (k−1)P + 1 (source) |
|---|---|---|---|
| 10 | 37 | 111 | P = 11,497, n = 103,474 (Kim) |
| 17 | 5,557 | 16,671 | P = 2,899,861, n = 46,397,777 (Monroe/Pouly, via Kim) |
| 26 | 198,259 | 594,777 | P = 2,125,065,391, n = 53,126,634,776 (Monroe/Pouly, via Kim) |
| 27 | 394,549 | 1,183,647 | P = 4,195,501,393, n = 109,083,036,219 (Monroe/Pouly, via Kim) |

At every other length from 9 to 28, the family's best block is below Kim's (`family_sweep_k9_to_28.txt`; the k = 27
and k = 28 sweeps stopped at a 400 s limit, so larger blocks there are not ruled out). Three of the four wins are at
lengths where Kim reused the previous length's block (10, 17, 26).

### How it was found

1. Symmetric SAT search found a 10-polychromatic block of size 111 = 3 × 37 (Kim only searched primes).
2. Drawing it as a 3 × 37 grid (`blocks_viz.png`, top right) showed that every column holds all three colours,
   shifting by one per cubic class: the formula above.
3. A fast checker for the formula (`fam3p.c`) swept every length from 9 to 28.

## Verification

All checks were written and run by us with separately written programs. None is an external review.


* **Blocks (independent, exhaustive): `orbcheck.c`.** It first checks directly that m(h·x) = m(x) for all x, for a
  multiplier h (h ≡ 1 mod 3, h ≡ g³ mod p). Then progressions with differences d and h·d have the same colours, so
  it checks every start a for one difference in each orbit (orbits built explicitly). All four blocks pass; every
  block fails at length k − 1 (control). For q = 111 and q = 16,671 it agrees with the plain brute force
  `polycheckc.c` (all 277,905,570 progressions for q = 16,671).
* **Bases (as used in Kim's Table 1; primes for k ≥ 13 from D. Monroe, arXiv:1603.03301, and B. Pouly, doi:10.5281/zenodo.23337824; re-verified exactly): `legcheck.c`, `legcheck2.c`.** A k-AP in {0, …, (k−1)P} either has
  difference P (only 0, P, …, (k−1)P, which alternate colours) or reduces mod P to a scaled window of k consecutive
  residues, so the base is valid iff no window has constant quadratic character on its nonzero elements. All four
  bases pass (k = 27 takes 5 minutes). The method agrees with a full brute force at k = 10 and rejects a bad prime.
* **W(3,10) certificate:** `W_3_10_len11485614.txt.gz` (11,485,614 digits, SHA-256 of the unzipped file
  `1ade86b84f426b9c808479e7eb95b23ee129e4471bcf8f9402d84cfe398ceb2b`) passes `verify_certificate.py`, which reads only
  the certificate. Direct scan with no use of the theorem (`brute111.c`, `direct_scan_111_log.txt`): every gap divisible by 111 (66,019,947,411 progressions) and every other gap from 1 to 84,000 (924,641,933,670): 990,661,881,081 progressions, none monochromatic, about 13.5% of all; the rest is covered by the proof.
* **W(3,17) full colouring** (773 billion positions, colours computed on the fly, `sample17.c`): 300,000,000 sampled
  progressions, including gaps that are multiples of q and of q·P, none monochromatic.

Block files (SHA-256 of unzipped text): q=111 `43d98c11…`, q=16671 `ef3cbe04…`, q=594777 `bbb00d53…`,
q=1183647 `dca72bb1…`. Rebuild any block with `python3 fam3p_block.py p 1 1 0`.

# Twelve new bounds for 4, 5 and 6 colours (6 Dec 2026)

Horton (Jay), with Claude (Anthropic). These follow from our three-colour results
(`../three-colour-3p-family/`, doi:10.5281/zenodo.24872105) and Kim's Corollary 2.2 (arXiv:2610.32000):

> If an h-colouring of Z_q is k-polychromatic and r ≥ h, then W(r,k) > q · (W(r − ⌈r/h⌉, k) − 1).

Kim's Tables 2–3 build the 4-, 5- and 6-colour bounds this way on top of his W(3,k). Rebuilding them on top of our
larger W(3,k), and using our 3p blocks where Kim used cubic blocks, gives:

| Bound | New | Kim (recomputed; matches his table) | Gain | Construction |
|---|---|---|---|---|
| W(4,17) | > 1,006,320,039,817,467 | 419,466,016,237,273 | ×2.40 | quartic q = 1301 × W(3,17) |
| W(4,26) | > 659,555,499,938,039,043,096 | 639,539,633,867,425,006,696 | ×1.03 | quartic q = 20873 × W(3,26) |
| W(4,27) | > 3,604,526,027,890,864,016,481 | 3,516,231,436,975,947,904,419 | ×1.03 | quartic q = 27917 × W(3,27) |
| W(5,17) | > 61,385,522,428,865,487 | 25,587,426,990,473,653 | ×2.40 | quintic q = 61 × W(4,17) |
| W(5,26) | > 1,326,366,110,375,396,515,666,056 | 1,286,114,203,707,391,688,465,656 | ×1.03 | quintic q = 2011 × W(4,26) |
| W(5,27) | > 11,372,279,617,995,675,971,997,555 | 10,974,158,314,801,933,409,691,699 | ×1.04 | **our twisted quintic q = 3155** × W(4,27) |
| W(5,28) | > 18,654,901,584,825,431,616,345,970 | 18,453,866,195,321,766,109,228,454 | ×1.01 | **our twisted quintic q = 3155** × W(4,28) |
| W(6,10) | > 132,050,104,158 | 115,395,136,066 | ×1.14 | Legendre q = 11497 × W(3,10) |
| **W(6,17)** | **> 16,776,361,383,796,992,357** | 2,914,869,346,832,810,077 | **×5.76** | **our cubic 3p block q = 16671 × W(4,17)** |
| W(6,26) | > 1,919,251,761,713,198,758,168,783,032 | 1,861,007,252,764,595,773,209,804,232 | ×1.03 | sextic q = 1447 × W(5,26) |
| W(6,27) | > 16,455,688,607,239,743,131,480,462,085 | 15,879,607,081,518,397,643,823,888,453 | ×1.04 | sextic q = 1447 × W(5,27) |
| W(6,28) | > 26,993,642,593,242,399,548,852,618,590 | 26,702,744,384,630,595,560,053,572,938 | ×1.01 | sextic q = 1447 × W(5,28) |

W(4,28) = Kim's (our 3p family does not beat W(3,28)); it is used unchanged for W(5,28).

W(6,17) gains twice: our 16,671 block replaces Kim's 6,949 block, and it multiplies the larger W(4,17).

## Verification

* `cascade.py` recomputes Kim's ten values by the same recurrence from his W(3,k); all match his published tables
  (3 significant figures), so the recurrence is applied exactly as he applies it. It then asserts each new value is larger.
* `primblock.c` re-verifies every Kim block used (quartic q = 1301, 20873, 27917; quintic 61, 2011, 3121; sextic 1447;
  cubic 6949 for comparison) by the exact window test: for prime q, every k-AP is d·(a window of k consecutive
  residues), and multiplying by d shifts the residue class. All valid; the controls (k − 1) fail. A full brute force over
  all progressions agrees for quartic 1301 (k = 16, 17 valid; k = 15 fails with 2,600 bad progressions) and quintic 61.
* The W(3,k) inputs and the 3p blocks are the audited results in `../three-colour-3p-family/`.

## A new 5-colour block: twisted quintic, q = 3155 = 5 × 631

Generalising the 3p twist (`famh.c`): q = m·p, m prime ≥ h, colour(u) = (quintic index of u mod p + f(u mod m)) mod h,
with a separate map g(u mod m) when p | u. For h = 5, m = 5, p = 631, primitive root 3, f = (0,4,3,2,1), g = (4,3,2,1,0)
gives a 27- and 28-polychromatic 5-colouring of Z_3155 (`block_h5_k27_q3155.txt`), above Kim's quintic q = 3121.
Brute force (`polycheckh.c`): all 9,950,870 progressions hit all five colours at k = 27 and k = 28; at k = 26,
25,200 fail (control). This is what improves W(5,27), W(5,28), W(6,27) and W(6,28) beyond the carry-through.

Sweep of the twisted family for h = 4 (m = 5, 7), h = 5 (m = 5, 7), h = 6 (m = 7), k = 9–28
(`twisted_h4_h5_h6_sweep.txt`): only the h = 5, k = 27–28 cells beat Kim; 4- and 6-colour twists fall short everywhere
(e.g. best quartic twist 8,743 vs Kim's 37,049 at k = 28).

Apart from the q = 3155 block, these are consequences of the 3p blocks plus Kim's theorem, not new constructions. Board check on 6 Dec 2026: no
4–6-colour bounds newer than Kim's found. Not externally reviewed.

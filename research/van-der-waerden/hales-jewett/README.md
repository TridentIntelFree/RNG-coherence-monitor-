# Hales–Jewett lower bounds from our van der Waerden bounds (6 Dec 2026)

Horton (Jay), with Claude (Anthropic). HJ(t,r) is the least n such that every r-colouring of the grid [t]^n contains a
monochromatic combinatorial line. Mouhib (arXiv:2611.22205, eq. (1)): **if W(r,t) > N then HJ(t,r) ≥ ⌊(N−1)/(t−1)⌋ + 1.**
(Colour a grid point by the colour of its coordinate sum; a line's sums form a t-term progression.) `hj_from_vdw.py`
recomputes everything and brute-force checks the reduction on a small case.

| Bound | From | Mouhib's table (17 Nov 2026) |
|---|---|---|
| **HJ(3,11) ≥ 604** | W(11,3) > 1,207 | 597 (+7) |
| **HJ(3,17) ≥ 1,827** | W(17,3) > 3,654 | 1,810 (+17) |
| **HJ(10,3) ≥ 1,276,180** | W(3,10) > 11,485,614 | 1,115,220 (+160,960) |
| HJ(3,13) ≥ 1,196 | W(13,3) > 2,392 | not listed |
| HJ(3,14) ≥ 1,270 | W(14,3) > 2,539 | not listed |
| HJ(3,15) ≥ 1,391 | W(15,3) > 2,782 | not listed |
| HJ(17,3) ≥ 48,343,583,773 | W(3,17) > 773,497,340,367 | not listed |
| HJ(26,3) ≥ 1,263,940,018,086,599 | W(3,26) > 31,598,500,452,164,952 | not listed |
| HJ(27,3) ≥ 4,965,992,637,365,796 | W(3,27) > 129,115,808,571,510,693 | not listed |

The first three improve entries of Mouhib's table, which derived them the same way from the van der Waerden bounds we
later beat. The rest are not in his table; they are the best bounds we know of, but we did not find a table listing
them, so we do not claim them as records. These are direct consequences of our van der Waerden results, not new
constructions. A 1 Dec 2026 paper (arXiv:2612.00469) lists best known HJ lower bounds; we could not read its table
(fetch rate limit), so check it before citing. Not externally reviewed.

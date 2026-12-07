# Status — 5 December 2026 (read this first when resuming)

**Published (7 Dec 2026 check):** W(r,3) paper doi:10.5281/zenodo.24853406; twisted cubic blocks doi:10.5281/zenodo.24872105; master compendium (24 bounds, all proofs) doi:10.5281/zenodo.24899245 — file checksums verified against the local build.

## Records held (best known as of 5 Dec 2026)

| colours | ours | previous best | found by |
|---|---|---|---|
| 11 | W(11,3) > 1207 | > 1193 (Mouhib, arXiv:2611.22205) | paired twin moves |
| 13 | W(13,3) > 2392 | > 2389 (arXiv:2611.41715) | start from Heule's 12-colour string + paired moves |
| 14 | W(14,3) > 2539 | > 2461 (arXiv:2611.41715) | start from Heule's 12-colour string + paired moves |
| 15 | W(15,3) > 2782 | > 2776 (arXiv:2611.41715) | paired twin moves from the published 2776 colouring (period 1369) |
| 17 | W(17,3) > 3654 | > 3620 (Mouhib, arXiv:2611.22205) | paired twin moves |

**Long progressions, three colours (new track):**

| | ours | previous best | found by |
|---|---|---|---|
| 3 colours, length 10 | W(3,10) > 11,485,614 | > 10,036,978 (Kim, arXiv:2610.32000) | twisted cubic block q = 111 = 3·37 × Kim's base. See `three-colour-3p-family/` (first found: 11,278,666, `three-colour-W3-10/`) |
| 3 colours, length 17 | W(3,17) > 773,497,340,367 | > 322,418,152,373 (Kim) | twisted cubic block q = 16,671 = 3·5557 (2.4× Kim) |
| 3 colours, length 26 | W(3,26) > 31,598,500,452,164,952 | > 30,639,564,694,458,152 (Kim) | twisted cubic block q = 594,777 = 3·198259 |
| 3 colours, length 27 | W(3,27) > 129,115,808,571,510,693 | > 125,953,055,019,377,007 (Kim) | twisted cubic block q = 1,183,647 = 3·394549 |
| 4–6 colours (12 bounds) | e.g. W(4,17) > 1.006·10^15, W(6,17) > 1.678·10^19 (×5.76) | Kim's Tables 2–3 | our W(3,k) and 3p blocks through Kim's Corollary 2.2. See `multicolour-cascade/` |
| Hales–Jewett (3 table entries) | HJ(3,11) ≥ 604, HJ(3,17) ≥ 1,827, HJ(10,3) ≥ 1,276,180 | Mouhib's table (597, 1,810, 1,115,220) | from our W bounds via Mouhib's eq. (1). See `hales-jewett/` |

**Correction:** W(8,3) > 533 is a valid colouring but **not a record** — L. Amaru published W(8,3) > 534 on
25 Nov 2026 (Zenodo, doi:10.5281/zenodo.24538011), which we missed before publishing. Amaru also has
W(7,3) > 345 and W(10,3) > 940. The published W(12,3) record is > 2329 (Heule 2017).

## Leaderboard, three-term progressions (as we know it on 5 Dec 2026)

2, 3, 4: exact (9, 27, 76) · 5: >170 Heule · 6: >225 Rabung–Lotts · 7: >345 Amaru · 8: >534 Amaru ·
9: >763 Heule · 10: >940 Amaru · 11: >1207 **ours** · 12: >2329 Heule · 13: >2392 **ours** · 14: >2539 **ours** ·
15: >2782 **ours** · 16: >3237 arXiv:2611.41715 · 17: >3654 **ours**

## What we learned

- Paired twin moves (`search/pair.c`) went further than the published whole-colouring search on 11 and 17 colours.
- Heule-style symmetric colourings can be rebuilt from symmetry alone in seconds (`w12-study/starter.py`,
  `symsat.py`, `orbls.c`): 12 colours (m = 1164, group order 12), 9 colours (m = 381, order 3), 7 colours (m = 171, order 3).
- Rigid vs extendable: the symmetric starts for 8, 11 and 17 colours extend easily; those for 7, 9 and 12 colours
  could not be extended by even one position (9-minute paired runs on 7 and 9; many methods on 12).
- 15 colours: twin search from the published 2776 colouring reached 2782 (new record, 5 Dec); climbing from our
  14-colour string had reached only 2726. 16 colours: neither approach extended the published 3237.
- Failed on 5 Dec: S(6) ≥ 539 (record 538, McKenna), S(7) ≥ 1779, WS(8) ≥ 7115, W(8,3) ≥ 535 from Amaru's 534.
  The twin method extends records that leave slack; it does not stretch near-perfect symmetric ones.
- 10 colours: from Heule's 888-long start, reached 921 (record 940).

## Starting points saved

- `starters/W_9_3_symmetric_len762.cert` — rebuilt symmetric 9-colour colouring (record needs length ≥ 764)
- `starters/W_7_3_symmetric_len342.cert` — rebuilt symmetric 7-colour colouring (record needs length ≥ 346)

## Next ideas

- **Done 5 Dec:** grouped-class blocks (dlog mod e, e ≤ 24, prime q) found nothing beyond Kim at k = 10 (q ≤ 6000),
  11 (≤ 7069), 12 (≤ 9433), 13 (≤ 10909), 17 (≤ 7321). Twisted cubic 3p family won at k = 10, 17, 26, 27.
- **Tried 5 Dec, no record:** W(2,7) > 3703. 387 symmetric block cases (q = 618–720) proved impossible, 9 open;
  ~477k twisted 2-colour blocks fail; index-of-coincidence study. See `two-colour-W2-7-attempt/`.
- **Next:** two-colour bounds at k = 10–27 (also raise W(3,k) as better bases); other twists (q = 9p with u mod 9, q = 3pp', twisting quartic/sextic classes), finish k = 27, 28 sweeps,
  and the k = 10 non-prime SAT scan above q = 251.

1. Break the 7/9/12 rigidity: start from non-symmetric or differently symmetric colourings, then paired search.
2. Test paired twin moves on Schur numbers (current: S(7) ≥ 1778, S(8) ≥ 5672, S(9) ≥ 18920, Amaru, Nov 2026).
3. Before claiming any record, search Zenodo, arXiv and GitHub for the newest bounds.

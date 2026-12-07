# New lower bounds for van der Waerden numbers W(r,3)

**Published:** Horton, J. B. (2026). *New lower bounds for five van der Waerden numbers W(r,3) via paired twin-move
local search* (Version 1). Zenodo. https://doi.org/10.5281/zenodo.24853406

**Master record (all three days, one place):** Horton, J. B. (2026). *Twin moves, twisted blocks and their consequences: 24 new lower bounds for van der Waerden and Hales–Jewett numbers* (Version 1). Zenodo. https://doi.org/10.5281/zenodo.24899245 — master PDF plus the full proofs zip (md5 c75b6581… and 390ad97f…, matching `vdW_HJ_master_2026-12-06.pdf` and `vdW_HJ_proofs_2026-12-06.zip`).

**Check the proofs in your browser:** https://tridentintelfree.github.io/RNG-coherence-monitor-/proofs/

**Correction (5 Dec 2026):** W(8,3) > 533 is valid but not a record — L. Amaru published W(8,3) > 534 on
25 Nov 2026 (doi:10.5281/zenodo.24538011), which we missed. Our current records are 11, 13, 14, 15 and 17 colours.
See `STATUS.md` for the full status.

**Correction to version 1 (Zenodo):** the leaderboard table lists Heule's published W(12,3) record as > 2328; the
published value is > 2329 (Heule 2017). None of our results depend on it. Corrected PDF in this folder.


**John Bowen Horton (Jay), with Claude — 4 December 2026**

W(r,3) is the smallest N such that every colouring of 1..N with r colours contains three evenly spaced
numbers x, x+d, x+2d of the same colour. A colouring of length N with no such triple proves W(r,3) > N.

| number | previous best | new bound | certificate |
|---|---|---|---|
| W(8,3)  | > 534 (Amaru, Zenodo, 25 Nov 2026) — **not a record** | > 533 (valid colouring) | `certificates/W_8_3_len533.cert` |
| W(11,3) | > 1193 (same paper) | **> 1207** | `certificates/W_11_3_len1207.cert` |
| W(13,3) | > 2389 (arXiv:2611.41715, Nov 2026) | **> 2392** | `certificates/W_13_3_len2392.cert` |
| W(14,3) | > 2461 (same paper) | **> 2539** | `certificates/W_14_3_len2539.cert` |
| W(15,3) | > 2776 (arXiv:2611.41715, Nov 2026) | **> 2782** | `certificates/W_15_3_len2782.cert` |
| W(17,3) | > 3620 (same paper) | **> 3654** | `certificates/W_17_3_len3654.cert` |

## New: three colours, long progressions (5 Dec 2026)

A new family of blocks, cubic residues mod p twisted by u mod 3 (size 3p), beats Kim's published bounds
(arXiv:2610.32000) at four lengths: **W(3,10) > 11,485,614**, **W(3,17) > 773,497,340,367** (2.4×),
**W(3,26) > 31,598,500,452,164,952** and **W(3,27) > 129,115,808,571,510,693**. Found by drawing a SAT-found
block and reading the formula off the picture. Published on Zenodo: doi:10.5281/zenodo.24872105. See [`three-colour-3p-family/`](three-colour-3p-family/);
the first result of the day (W(3,10) > 11,278,666) is in [`three-colour-W3-10/`](three-colour-W3-10/).
On 6 Dec these carried through Kim's recurrence to **twelve 4-, 5- and 6-colour bounds** (one with a new 5-colour block), including W(6,17) > 1.678·10^19
(5.76× Kim). See [`multicolour-cascade/`](multicolour-cascade/).

See [`PAPERS.md`](PAPERS.md) for an index of every paper and its proofs.

## Proof

Each certificate is the proof. It is a string with one letter per position (a = colour 1, b = colour 2, …).
Check it yourself, with nothing but Python:

    python3 verify.py certificates/W_8_3_len533.cert
    # length 533 colors 8 monochromatic 3-APs 0

`verify.py` tests every pair of same-coloured positions (i, j) for the third point 2j − i. Output must say 0.
The results were also confirmed with a second, separately written checker that enumerates every (x, d).

SHA-256 of the certificates:

    10e165f1a482891f6636bb4b28d11f95c9269d09b35bb6e771278e68c28a76b4  W_8_3_len533.cert
    3d0a2e02de3bd4fab75863e7abad2ea5495eb1d6308ec851a1b31cf4ba07fcd3  W_11_3_len1207.cert
    b2221be9491194813cf0f081958e8f50baf63881799922202834414501397bda  W_17_3_len3654.cert
    317284afad52302d557ef1723417e770ac60f31760466afee387c5606af07fb6  W_13_3_len2392.cert
    2feeb8b58e22f46b492cc4208566bbc2c0c58313854097312a46533635b3e6cd  W_14_3_len2539.cert
    9544abb19f5ff1447d8dafaed0a0e13bc88fabddbfb57598a303cf7ab6361146  W_15_3_len2782.cert

## How they were found — and what is not new

The method is **not ours**. It is the whole-colouring local search of Mouhib (arXiv:2611.22205): start from
Heule's published colourings (github.com/marijnheule/vdWaerden), append one position with a random colour,
and repair with tabu search over monochromatic 3-term progressions. Our implementation (`search/ext.c`)
keeps the list of bad progressions incrementally and was run longer. On its own it gave > 533, > 1196 and > 3650. Runs: two CPU cores, minutes each (W(11,3) > 1196 appeared within 16 seconds).

## New method: paired twin moves (`search/pair.c`)

Folding the records at Heule's period m shows they stay 89–95% periodic, far above what leftover structure
explains (about 30%, 64% and 74% if changes ignored the period), and changes come in twin pairs: in the
8-colour record, 112 of 119 changed positions changed together with their twin x + m, 101 of them to the same
colour. A one-position search has to pass through a worse state between changing one twin and the other.

So we added a **paired move**: recolour x and its twin x ± m in one step, scored exactly (bad triples through
each, excluding those containing both, plus the shared triples (x, x+m/2, x+m), (x, x+m, x+2m), (x−m, x, x+m)
once). Each step takes the best single or paired move. Same seeds and time limits:

- 8 colours: 533 in 3 seconds, against 73 seconds for the baseline to reach 521.
- 11 colours: 1207 within 3 minutes, past 1196 where the baseline stalled for two 9-minute runs.
- 17 colours: 3651, then 3654 after a further 9-minute paired run.

As far as we found, paired twin moves have not been used for these bounds before (Heule imposes symmetry as hard
SAT constraints; Mouhib's search moves one position at a time). We cannot rule out prior use elsewhere.
Usage: `pair <start.cert> <colours> <seconds> <seed> <outprefix> <period>`.

## Climbing the alphabet: 13 and 14 colours

Heule's 12-colour colouring (length 2328) is unusually strong next to the published 13- and 14-colour bounds
(2389 and 2461). Starting from it with one or two extra colours available, the paired search (period 1164) reached
2392 colours-13 and 2539 colours-14 in 9-minute runs. The same climb toward 15 colours (record 2776) reached 2726
and toward 16 colours (record 3237) reached 2964. Merging colours down from our 17-colour record and repairing
(`search/fix.c`) did not reach a valid colouring at 2780 or 3240 either. W(15,3) and W(16,3) stay open for us.

## Fifteen colours (5 Dec 2026)

Starting from the published W(15,3) > 2776 colouring of Roldán-Pensado, Raggi and Garibay (arXiv:2611.41715;
certificates at github.com/mraggi/sidon-ramsey-verification), which is 97% periodic with period 1369, the paired
twin-move search (`search/pair.c`, period 1369) reached **2782** in under 8 minutes. The authors report that their
own local search, from the same colouring, "reached 2776 and then stopped improving." A further 9-minute run from
2782 did not extend it. The same approach did not extend their W(16,3) > 3237 colouring.

## Hidden multiplicative symmetry (`search/holo.c`)

Counting positions from 1, Heule's colourings are exactly symmetric under multiplication: for a group of
multipliers g (4 for 8 colours, 28 for 11, 14 for 17, 12 for 12 colours, including the identity), the colour at
g·x mod m is a fixed relabelling of the colour at x. Our records keep 83–89% of these relations on average.
`holo.c` adds "holographic" moves that recolour x and its image g·x together under the matching relabelling.
In 9-minute runs it moved neither W(12,3) nor W(11,3) further. Negative so far.

## Why W(12,3) will not move (`w12-study/`)

Heule's 12-colour colouring is a block of length 1164 written twice, and positions p and g·p (mod 1164, counting
from 1) share a colour for every g in a cyclic group of order 12 generated by 469. Searching only inside that
structure, a SAT solver (`symsat.py`, Glucose with colour-symmetry breaking) rebuilt a valid length-2328 colouring
in about 1 second, and an orbit-level tabu search (`orbls.c`) did it in 718 steps.

Any block of length 1165 or more would beat the record. We scanned every block length 1165–1320 and every
multiplicative group of order 2, 3, 4, 6, 8, 12 or 24 (`scan.py`): 675 candidates have no progression inside a
single orbit (`candidates_m1165-1320.txt`). SAT (60 s each) proved 2 impossible and left the order-24/12 rest
undecided; the orbit search (5 s each) solved none of 163 tried, the closest (m = 1227, order 24) still 35 orbit
conflicts away; the unrestricted paired search could not repair the two best near-misses (lengths 2454, 2382).
Heule's colouring appears to sit at the edge of its structural family. Strong evidence, not proof: 512 candidates
were not run through the orbit search and undecided SAT cases were not run longer.

## Full report

`van_der_Waerden_new_bounds_2026-12-04.pdf` — findings, methodology, search times, record log, negative results
and all current certificates.

## Negative results: three new methods that did not work

We tried to move **W(12,3)** (published record > 2329, Heule 2017), where the method above makes no progress at
all from Heule's periodic length-2328 colouring. All three failed. They are recorded so nobody has to repeat them blind.

1. **Cyclic insertion** (`search/cyc.c`). Keep the colouring as one block written twice, insert a new
   position inside the block, and repair both copies together (+2 length per success). It could not grow the
   block even for 8 colours (stuck at 510 in 2 minutes). Heule's periodic blocks appear locally maximal:
   growth requires breaking the periodic symmetry.
2. **Interior insertion** (`search/ins.c`). Insert the new position anywhere instead of at the end.
   Worse than appending on 8 colours (516 vs 521, same seed and time); no progress on 12 colours in 9 minutes.
3. **Nested colours** (`search/nested12_seed_888.cert`). Treat 12 colours as 3 × 4: cross a cyclic
   3-colouring of Z_12 with Heule's cyclic 4-colouring of Z_37 (colour = 4·a + b), giving an AP-free seed of
   length 888, then grow it with the local search. It reached 1113 in 9 minutes — far below 2328.

Paired moves do not move it either. The published record W(12,3) > 2329 (Heule 2017) stands. Moving it needs a genuinely different idea.

## Note

These are improvements to single table entries, not new theory. Better values may exist that we have not
seen; previous bests were checked against arXiv:2611.22205 and the sources it cites, on 4 December 2026.

# New lower bounds for three van der Waerden numbers

**John Bowen Horton (Jay), with Claude — 4 December 2026**

W(r,3) is the smallest N such that every colouring of 1..N with r colours contains three evenly spaced
numbers x, x+d, x+2d of the same colour. A colouring of length N with no such triple proves W(r,3) > N.

| number | previous best | new bound | certificate |
|---|---|---|---|
| W(8,3)  | > 522  (Mouhib, arXiv:2611.22205, Nov 2026) | **> 533**  | `certificates/W_8_3_len533.cert` |
| W(11,3) | > 1193 (same paper) | **> 1196** | `certificates/W_11_3_len1196.cert` |
| W(17,3) | > 3620 (same paper) | **> 3650** | `certificates/W_17_3_len3650.cert` |

## Proof

Each certificate is the proof. It is a string with one letter per position (a = colour 1, b = colour 2, …).
Check it yourself, with nothing but Python:

    python3 verify.py certificates/W_8_3_len533.cert
    # length 533 colors 8 monochromatic 3-APs 0

`verify.py` tests every pair of same-coloured positions (i, j) for the third point 2j − i. Output must say 0.
The results were also confirmed with a second, separately written checker that enumerates every (x, d).

SHA-256 of the certificates:

    10e165f1a482891f6636bb4b28d11f95c9269d09b35bb6e771278e68c28a76b4  W_8_3_len533.cert
    787f7b9e2c86138a5a10aaf5faa5a134d6db28ecd25c87d18dac88e359940da5  W_11_3_len1196.cert
    0dde717747c441a65a8ceae4d572aa4fb43c0a04c7883b4225e2c99ea6f7d44b  W_17_3_len3650.cert

## How they were found — and what is not new

The method is **not ours**. It is the whole-colouring local search of Mouhib (arXiv:2611.22205): start from
Heule's published colourings (github.com/marijnheule/vdWaerden), append one position with a random colour,
and repair with tabu search over monochromatic 3-term progressions. Our implementation (`search/ext.c`)
keeps the list of bad progressions incrementally and was run longer. The gains come from that, not from a
new idea. Runs: two CPU cores, minutes each (W(11,3) > 1196 appeared within 16 seconds).

## Negative results: three new methods that did not work

We tried to move **W(12,3)**, where the method above makes no progress at all from Heule's length-2328
colouring. All three failed. They are recorded so nobody has to repeat them blind.

1. **Cyclic insertion** (`search/cyc.c`). Keep the colouring as one block written twice, insert a new
   position inside the block, and repair both copies together (+2 length per success). It could not grow the
   block even for 8 colours (stuck at 510 in 2 minutes). Heule's periodic blocks appear locally maximal:
   growth requires breaking the periodic symmetry.
2. **Interior insertion** (`search/ins.c`). Insert the new position anywhere instead of at the end.
   Worse than appending on 8 colours (516 vs 521, same seed and time); no progress on 12 colours in 9 minutes.
3. **Nested colours** (`search/nested12_seed_888.cert`). Treat 12 colours as 3 × 4: cross a cyclic
   3-colouring of Z_12 with Heule's cyclic 4-colouring of Z_37 (colour = 4·a + b), giving an AP-free seed of
   length 888, then grow it with the local search. It reached 1113 in 9 minutes — far below 2328.

W(12,3) > 2328 (Heule 2017) stands. Moving it needs a genuinely different idea.

## Note

These are improvements to single table entries, not new theory. Better values may exist that we have not
seen; previous bests were checked against arXiv:2611.22205 and the sources it cites, on 4 December 2026.

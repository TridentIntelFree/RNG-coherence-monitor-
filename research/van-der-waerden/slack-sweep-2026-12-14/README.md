# Slack sweep, week of 14 Dec 2026: W(5,10) > 13,086,046,369

J.B. Horton (Jay), with Claude (Anthropic) doing the search, computation and checks. 14 Dec 2026.

## Headline

| | new | board (leapsinbounds.org, 14 Dec 2026) | gain |
|---|---|---|---|
| **W(5,10)** | **> 13,086,046,369** | > 8,327,484,046 (Monroe 2017) | **×1.57** |
| W(6,10) | > 132,050,104,269 | > 132,050,104,158 (ours, 6 Dec) | +111 (carry-through) |
| W(4,11) | > 12,859,645,948 | > 12,859,645,887 (Kim) | +61 (carry-through) |
| W(5,11) | > 229,154,674,516 | > 229,154,673,429 (Kim) | +1,087 (carry-through) |
| W(6,11) | > 13,978,435,145,476 | > 13,978,435,079,169 (Kim) | +66,307 (carry-through) |

The carry-through rows only pass on two recent +1 gains by others (W(4,10) ≥ 1,189,640,580, S. Bendkule, attested;
W(3,11) ≥ 210,813,869, attested). W(5,10) is a new construction step.

## The W(5,10) construction

Block: Z_11 coloured by the quintic class of u (dlog_2(u) mod 5; 0 gets class 0). The two members of each class are
{x, −x}. A 10-term progression mod 11 with d ≠ 0 covers 10 of the 11 residues, so it misses at most one nonzero residue
and still meets every class: the block is 10-polychromatic with 5 colours.

Kim's Corollary 2.2 (arXiv:2610.32000) with h = 5, q = 11: W(5,10) > 11 · (W(4,10) − 1) = 11 · 1,189,640,579.
Explicitly: x = 11y + u gets colour e, where e is the b(y)-th element of {0..4} minus {class(u)}, and b is the
4-colouring of W(4,10).

This is Kim's own corollary with a small block that the board's W(5,10) (2017) never used. Blankenship's recursion
needs p ≤ k, so p = 11 is out of its reach; the pairing {x, −x} is what makes 11 work at length 10.

## Checks

* Block: exhaustive over all 10-APs mod 11 (`blk2.c`, window test, exact for prime q); fails at length 9 (control).
* End-to-end on a prefix: the product on the first 68,982 integers of the W(4,10) colouring (758,802 integers,
  `prod5.py`) passes the leaps-in-bounds checker by modulus 11 and by modulus 126,467, **and** a full brute force of
  every 10-term progression (66 s). Length 9 fails (control).
* Literature: leaps-in-bounds' review (complete through Kim 2026, Amaru, Mouhib, IRSI) has 8,327,484,047 as the best
  W(5,10); web search 14 Dec found nothing newer.

## Sweep

`blk2.c` finds the largest prime q whose c-th power-residue colouring makes every k-window meet ≥ a+1 classes, for
k = 3–11, c ≤ 24 (`res.txt`). `dp.py` stacks blocks (t base colours → ⌈ct/a⌉ colours) over the current board.
It reproduces Kim's 97 (k = 9) and 1087 (k = 11) blocks; the five rows above are everything that beats the board.
A SAT scan for composite 5-colour blocks at k = 10 found none for q = 13, 17, 19 (UNSAT); larger q too slow so far.

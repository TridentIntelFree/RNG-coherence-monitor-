# Spherical codes, dimension 4

Place N points on the unit sphere in four dimensions so the largest cosine between any two is as small as possible.
Scoreboard: https://spherical-codes.org (maintained by Henry Cohn).

`dim4/4_N.txt` holds codes that beat that table when compared on 16 Dec 2026. Not submitted yet, so none is an accepted record.
`verify.py` rechecks them against the live table.

How they were found: a search over codes symmetric under a cyclic rotation group. Every hit used a rotation turning both
planes at equal rates, or equal rates with a further turn of order 2 or 3 (a Hopf rotation, so the points lie in matching rings).
The symmetry was then released and each code polished to full double precision.

Symmetric and Hopf-based constructions are known (for example arXiv:2008.10728). The claim here is the individual bounds, not the idea.

## The ladder (16 Dec 2026, afternoon)

33 codes, improving 101 sizes N in total (a code for N points also serves slightly smaller N). Values in `results-2026-12-16.txt`.

- **Rungs.** Nearly all symmetric hits are k rings of m points, N = m*k, where 2*pi/m is just above the smallest angle of the code:
  points along a ring nearly touch, which fixes m for each range of N. Seen: m=15 (360), 16 (432), 17 (510, 527, 544), 18 (612, 630),
  19 (703, 722, 741, 760), 20 (860), 21 (966, 987, 1008). Two exceptions with shorter rings: 351 = 9*39 and 648 = 12*54.
- **Ring moves** (`search/rung.c`): take out one to three whole rings, put them back elsewhere, re-settle, keep if no worse.
  This is the paired "twin move" idea with a full ring as the unit. Whether it beats single-point moves has not been measured.
- **Between rungs** (`search/rel.c`): drop the symmetry, add a few points in the deepest gaps, move the most crowded points, re-settle.

Repeat runs return the same best rung values; sizes between rungs were still improving when the run stopped.
Some between-rung codes may still gain in late digits from longer polishing.

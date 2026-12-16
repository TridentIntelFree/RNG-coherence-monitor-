# Spherical codes, dimension 4

Place N points on the unit sphere in four dimensions so the largest cosine between any two is as small as possible.
Scoreboard: https://spherical-codes.org (maintained by Henry Cohn).

`dim4/4_N.txt` holds codes that beat that table when compared on 16 Dec 2026. Not submitted yet, so none is an accepted record.
`verify.py` rechecks them against the live table.

How they were found: a search over codes symmetric under a cyclic rotation group. Every hit used a rotation turning both
planes at equal rates, or equal rates with a further turn of order 2 or 3 (a Hopf rotation, so the points lie in matching rings).
The symmetry was then released and each code polished to full double precision.

Symmetric and Hopf-based constructions are known (for example arXiv:2008.10728). The claim here is the individual bounds, not the idea.

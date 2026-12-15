# New lowest known energy for the Thomson problem at N = 759 (15 Dec 2026)

J.B. Horton, with Claude (Anthropic) building and running the search.

| | energy (s = 1, unit sphere) |
|---|---|
| **this work** | **276490.0582366383** |
| Cambridge Riesz database / Amore & Wales, J. Chem. Phys. 165, 164104 (2026) | 276490.0843822 |
| improvement | **0.0261456** |

- Configuration: `results/N759-nested.dat` (759 rows, x y z).
- Energy recomputed at 40 significant digits (mpmath, points projected exactly onto the unit sphere): 276490.05823663833013.
  Minimum pair distance 0.1238.
- Found by the search farm's **nested** start: the best 192-dot layout found, every triangle split in four
  (4·192 − 6 = 762 dots), the 3 highest-energy dots removed, then the ouroboric cycle (focus moves at flaws, alternating with
  whole-ball shakes). **Two of the four independent seeds reached the same energy**, at 45 and 52 minutes.
- Different flaw structure from the database layout: 25 five-neighbour and 13 seven-neighbour dots (database: 24 and 12).
- Literature check 15 Dec 2026: no other improvement at N = 759 found (the December arXiv:2612.09066 covers
  722/743/745/777; arXiv:2611.17776 covers 912/1382/2502).

Same night, N = 722 (nested start): 249926.0825682, below the Cambridge value 249926.1418749 but above
arXiv:2612.09066's newer 249926.0646954.

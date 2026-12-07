# Papers and proofs: index

John Bowen Horton (Jay), with Claude (Anthropic) as research assistant. Every claim below has a certificate
and a checker in this folder. Status as of 7 December 2026.

**Master record (everything below in one PDF + proofs zip):** Horton, J. B. (2026). *Twin moves, twisted blocks and their consequences: 24 new lower bounds for van der Waerden and Hales–Jewett numbers* (Version 1). Zenodo. https://doi.org/10.5281/zenodo.24899245 — master PDF plus the full proofs zip (md5 c75b6581… and 390ad97f…, matching `vdW_HJ_master_2026-12-06.pdf` and `vdW_HJ_proofs_2026-12-06.zip`).


## 1. Three-term progressions, many colours: W(r,3)

**Paper:** [`van_der_Waerden_new_bounds_2026-12-04.pdf`](van_der_Waerden_new_bounds_2026-12-04.pdf)
(published on Zenodo: doi:10.5281/zenodo.24853406)

**Method:** paired twin moves (recolour x and x ± P together), plus starting from a strong string with fewer colours.

| Bound | Certificate | Status |
|---|---|---|
| W(11,3) > 1207 | `certificates/W_11_3_len1207.cert` | current best known |
| W(13,3) > 2392 | `certificates/W_13_3_len2392.cert` | current best known |
| W(14,3) > 2539 | `certificates/W_14_3_len2539.cert` | current best known |
| W(15,3) > 2782 | `certificates/W_15_3_len2782.cert` | current best known (found after the paper; not in the PDF) |
| W(17,3) > 3654 | `certificates/W_17_3_len3654.cert` | current best known |
| W(8,3) > 533 | `certificates/W_8_3_len533.cert` | **valid but not a record**: Amaru's W(8,3) > 534 (25 Nov 2026) was missed. The PDF and the Zenodo v1 still list it as a record; corrected in the Zenodo description, README and STATUS |

Checkers: `verify.py` and the browser checker at `/proofs/`.

## 2. Three colours, long progressions: W(3,k)

**Paper:** [`three-colour-3p-family/W3k_twisted_cubic_blocks_2026-12-05.pdf`](three-colour-3p-family/W3k_twisted_cubic_blocks_2026-12-05.pdf)
(published on Zenodo 5 Dec 2026: doi:10.5281/zenodo.24872105)

**Method:** symmetric SAT search for polychromatic blocks, then *twisted cubic blocks* of size 3p, read off a
picture of a SAT-found block. Product construction from Kim (arXiv:2610.32000); Legendre base primes as in Kim's Table 1, from Monroe (arXiv:1603.03301) and Pouly (doi:10.5281/zenodo.23337824) for k ≥ 13.

| Bound | Previous best (Kim) | Proof files (in `three-colour-3p-family/`) |
|---|---|---|
| W(3,10) > 11,485,614 | 10,036,978 | full certificate `W_3_10_len11485614.txt.gz`, `verify_certificate.py`, direct scan log |
| W(3,17) > 773,497,340,367 | 322,418,152,373 | block `block_k17_q16671.txt`, `orbcheck.c`, `legcheck.c`, `sample17.c` |
| W(3,26) > 31,598,500,452,164,952 | 30,639,564,694,458,152 | block `block_k26_q594777.txt.gz`, `orbcheck.c`, `legcheck2.c` |
| W(3,27) > 129,115,808,571,510,693 | 125,953,055,019,377,007 | block `block_k27_q1183647.txt.gz`, `orbcheck.c`, `legcheck2.c` |

**Follow-on (6 Dec 2026, not yet on Zenodo):** twelve 4-, 5- and 6-colour bounds (plus a new twisted quintic block, q = 3155) from the same blocks via Kim's
Corollary 2.2, e.g. W(6,17) > 16,776,361,383,796,992,357 (×5.76). See [`multicolour-cascade/`](multicolour-cascade/).

**Hales–Jewett (6 Dec 2026):** HJ(3,11) ≥ 604, HJ(3,17) ≥ 1,827 and HJ(10,3) ≥ 1,276,180 from our van der Waerden
bounds via Mouhib's reduction. See [`hales-jewett/`](hales-jewett/).

**Earlier the same day (superseded, still valid):** [`three-colour-W3-10/W_3_10_new_bound_2026-12-05.pdf`](three-colour-W3-10/W_3_10_new_bound_2026-12-05.pdf),
W(3,10) > 11,278,666 from a size-109 block. Its README carries a correction: Kim did try grouping six
residue classes into three colours. The PDF's sentence saying otherwise is wrong.

## Audit, 5 Dec 2026

All certificates, blocks, bases and products re-verified from a fresh clone with newly written code
(no errors found). Fixed after the audit: base-prime credit (Monroe, Pouly) and wording that the checks are
ours, not an external review. Still open: items 1, 2 and 4 below; the first W(3,10) PDF was not sent to Zenodo.

## Known issues

1. The 4 Dec PDF lists W(8,3) > 533 as a record (wrong; see above) and lacks W(15,3) > 2782.
2. The first W(3,10) PDF says Kim used only one class per colour (wrong; see above).
3. Bounds for k = 26 and 27 rest on Kim's bases, which we re-verified with an exact window test rather than a
   brute force over all progressions (impossible at that size). The test is proved in `legcheck.c` and agrees
   with brute force at k = 10.
4. The k = 27 and k = 28 family sweeps stopped at a 400 s limit, so larger blocks may exist there.

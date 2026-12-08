# Free-twist blocks (lead from the atlas)

The atlas found a k = 9 block of size 33 = 3 × 11 that no power-residue family explains. Decoded exactly:
colour(u) = g(u mod 11) + 2·(u mod 3) (mod 3) with an arbitrary base pattern g on Z_11 (11 ≡ 2 mod 3, so no cubic residues).
So the 3p twist does not need a power-residue base. `ftsat.py k m s` searches all g for q = 3m by SAT
(SAT → block saved and verified on the full block; UNSAT → proof no free-twist block of that shape exists).
Calibration: rebuilds q = 33 (k = 9) and q = 111 (k = 10) in seconds.
Target: k = 12 with q > 1,087 (Kim's block, which he reuses from k = 11) — any hit is a new W(3,12) bound.

# Polychromatic block atlas (discovery mode)

Goal: find every size q at which a 3-colour k-polychromatic block of Z_q exists (every k-term progression mod q meets
all three colours), with **no family and no symmetry assumed**, then flag the blocks that no known construction explains.
Known constructions tested (`hcegar.py` + `hcheck.c`): q = M·p, colour = h(discrete log mod e, u mod M) — this
contains Rabung/Kim power-residue blocks, Kim's grouped classes and our twisted 3p blocks.

- `atlas.py k qmin qmax secs outdir` — SAT (Glucose) per q: SAT (block saved), UNSAT (proof none exists) or TIMEOUT.
- `report.py outdir` — writes `SUMMARY.md`, `classified.json`, `atlas_map.png`, `anomalies.png`.
- `run_atlas.sh` — the scheduled run (k = 7–10).

Anomalies are leads, not results: a picture of one is how the 3p family was found (from the q = 111 block).

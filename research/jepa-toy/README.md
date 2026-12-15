# Toy JEPA: testing J.B. Horton's ideas (15 Dec 2026, ~00:15)

World: one ball bouncing in a 16×16 box. Each model learns, with no labels, to predict the *summary* of the next
moment (JEPA). Then it rolls its own predictions forward and a simple read-out checks where it thinks the ball is.
Error is in pixels. "Stay put" (guess the ball never moves) is the floor to beat.

**Nesting / ouroboric cycle** (`nested`): a slow level predicts the big picture 8 steps out ("unity"); a fast level
fills in each step inside that window, steered by it ("focus"); every 8 steps it re-anchors and goes round again.

| error after N steps (3 seeds) | 16 steps | 32 steps | 16, with a second ball | 32, with a second ball |
|---|---|---|---|---|
| flat JEPA | 2.73 / 2.55 / 2.97 | 5.91 / 5.57 / 5.83 | 3.99 / 3.95 / 4.00 | 6.94 / 6.26 / 6.67 |
| **nested (ouroboric)** | **1.78 / 1.99 / 2.06** | **3.94 / 4.13 / 4.34** | **3.55 / 3.60 / 3.80** | **5.82 / 5.75 / 5.74** |
| stay put | 6.09 | 7.60 | | |

Nested wins on every seed: about 28% less error at 32 steps, 13% less with the distractor. Short range (1–4 steps)
is a tie. Both notice the dropped-in ball almost perfectly from prediction error (AUC 0.98–0.996).

**Flybrain** (mushroom-body encoder: 51 glomeruli → 1,917 Kenyon cells, 5% winner-take-all, 5 fading MBON
compartments), seed 0: used as the *encoder* it lost too much position information (32-step error 7.6, at the
stay-put floor), and its familiarity signal barely noticed the second ball (AUC 0.57). In Jay's own tool the fly
brain is a *readout*, never an input, so the encoder seat was the wrong job. Next: test it in its own seat, as a
readout over the learned summaries, on a subtler surprise where prediction error alone is not already near-perfect.

Run: `pip install torch numpy; python toy_jepa.py 0` (all four models, ~4 min on 2 CPU cores);
`ONLY=flat,nested python toy_jepa.py 1 2` for the seed check.

## v2: harder world, flybrain as a readout (15 Dec 2026, ~01:30) — `jepa_v2.py`

World: two balls (bright and dim) with gravity in a 24×24 box, bouncing off walls **and each other**.
Readout: a small learned network (same for every model). A straight-line readout failed even on raw pixels here.
Runs: flat 2–3 seeds, nested 2 seeds (stopped early for time; the pattern was consistent).

| error after N steps (px) | 1 | 4 | 8 | 16 | 24 | 32 | 48 |
|---|---|---|---|---|---|---|---|
| flat JEPA | 2.09 | 3.71 | 6.08 | 8.74 | 10.14 | 11.16 | 13.90 |
| **nested (ouroboric)** | **1.71** | **2.89** | **4.15** | **6.02** | **7.06** | **8.48** | **9.75** |
| stay put (true positions) | 0.61 | 2.39 | 4.60 | 7.63 | 8.75 | 8.93 | 8.15 |

Nested beats flat at every horizon (about 30% less error from 16 steps on). Flat never beats "stay put"; nested
beats it from 8 to 32 steps. (The ~1.7 px readout error is why stay put wins at 1–4 steps: it uses the true positions.)

Surprises at step 20 (AUC, 0.5 = chance; flat / nested):
| event | raw prediction error | fly: mushroom body | fly: ring | raw + fly |
|---|---|---|---|---|
| gravity flips | 0.59 / 0.63 | 0.50 / 0.48 | 0.51 / 0.51 | 0.56 / 0.56 |
| ball speeds up | 0.80 / 0.80 | 0.70 / 0.69 | 0.46 / 0.47 | 0.79 / 0.78 |
| third ball | 0.83 / 0.82 | 0.57 / 0.56 | 0.39 / 0.25 | 0.68 / 0.59 |

Flybrain readout of the error stream, as wired: the mushroom body picks up a real signal from the *pattern* of errors
alone (0.69–0.70 on the speed-up, with error size divided out by its gain control), but raw error size carries more,
and adding the fly diluted it. The ring was wired to the two directions normal errors vary most; new events push
errors in new directions, so it was looking the wrong way (below chance on the third ball). Both are wiring choices,
not verdicts on the circuit.

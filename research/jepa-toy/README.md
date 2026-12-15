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

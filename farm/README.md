# Search farm

Runs many related searches at once on GitHub Actions and saves every answer to `farm/results/`.

**What it searches for.** 4-colourings of the complete graph on 51 points with no single-colour triangle.
One would prove the four-colour triangle Ramsey number R(3,3,3,3) is at least 52, beating the 1973 bound of 51.

**How a job works.**
1. A job is a shape: some symmetric blocks (copies of a small number group) plus some free points.
   Inside the blocks, one decision colours a whole class of edges, which shrinks the problem.
2. The shape becomes a SAT formula. Four solver set-ups race on it (CaDiCaL, Glucose, MapleChrono,
   and CaDiCaL with the "at most 16 per colour" law added). The first definite answer wins.
3. A colouring that is found is re-checked by an independent checker before it is reported as `FOUND`.
   `impossible` means a solver proved no colouring of that shape exists. `undecided` means time ran out.

**Run it.** Edit `jobs.json` (or the engine) and push to the `search-farm` branch; each push starts a batch.
Each job gets up to 2 hours. Hard shapes are split into 64 pieces (cube and conquer); a shape is impossible only if every piece is. Batch 1 results are kept in `results/batch1`. Results land in `farm/results/RESULTS.md`.

Locally: `pip install python-sat`, then `python farm/engine.py <job-id> <seconds>`.

Design ideas: John Bowen Horton. Engine written with Claude (Anthropic).

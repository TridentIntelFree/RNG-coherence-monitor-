# Thomson search farm

N dots on a ball, all pushing each other away: find the arrangement with the lowest total energy
(sum of 1/distance over all pairs). Records: the Cambridge Riesz Energy Database (s = 1), N = 512–9913,
minus improvements published since (`records.json`). This farm works on the 38 sizes from 512 to 972.

**Ideas tested (J.B. Horton's frameworks, applied):**
- **Nesting** (`start: nested`): the best layout of M dots, with every triangle split in four (4M − 6 dots),
  extra dots removed: a small pattern inside a big one.
- **Ouroboric cycle** (`src/cycle.c`): alternate *focus* moves (shake a patch around a flaw, a dot without 6
  neighbours) with *unity* moves (a gentle shake of the whole ball), relax, keep whatever is lower.
- `start: record` runs the same cycle from the current record layout.

Each job: one size, one start, 4 seeds in parallel for about 2 hours. Energies are recomputed exactly
(math.fsum over all pairs) before comparing. A lower layout is saved as `results/<job>.dat`.
Results: `results/RESULTS.md`. Engine written with Claude (Anthropic).

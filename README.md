# tva-antenna: switched-energy time-varying small antennas vs. the Chu limit

A from-scratch simulation research project, sibling to `../sem-ai/`,
following the same RSI (Recursive Self-Improving) research protocol:
persistent research-state files, local-only git checkpoints, and
honest write-ups of negative/refuted results alongside confirmed
ones.

## The question

Chu (1948) / McLean (1996) bound how much bandwidth a *static,
linear, time-invariant* electrically-small antenna can radiate for a
given size (ka). Carl E. Baum's switched-oscillator notes describe a
genuinely *time-varying* alternative: store energy slowly in a
high-Q resonant structure, then dump it through a fast switch --
conceptually the RF analogue of Q-switching a laser. Does that
synthesize radiated bandwidth beyond what Chu's bound allows for the
same physical size, and if so, at what cost?

See `../Baum_Notes_Breakthrough_Opportunities.md` section #3 for the
original brainstorm this project picks up.

## What's been found so far

**V1 (confirmed):** gating a Chu-bound resonator's natural decay
with a fast switch widens its radiated bandwidth beyond the *same
structure's own natural (ungated) linewidth*, on a clean, monotonic
tradeoff curve against radiated-energy efficiency that is essentially
independent of electrical size ka once normalized by the resonator's
own decay time constant. There's a near-free region (cutting the
decay off at ~1-2x its natural amplitude time constant gives 4-40%
more bandwidth at 86-98% efficiency) before the tradeoff gets steep
(100s-1000x more bandwidth at <2% efficiency). See
`VALIDATED_KNOWLEDGE.md` V1 for the full table and an important
methodology catch along the way (a definition-mismatch between the
textbook Chu formula's bandwidth convention and the simulated
90%-power metric, which looked like an 8.9x "free win" before being
traced to the mismatch and fixed by comparing same-structure,
same-metric instead).

## Project layout

- `src/tva/chu_limit.py` -- static Chu/McLean bound (textbook
  physics, the yardstick).
- `src/tva/gated_resonator.py` -- the gated-release circuit model
  (RLC ring-down, truncated by a switch; spectrum and
  radiated-energy-fraction analysis).
- `src/tva/gated_vs_chu_experiment.py` -- V1's experiment script.
- `tests/` -- regression tests for both physics modules.
- Research-state files: `RESEARCH_OBJECTIVE.md`, `HYPOTHESES.md`,
  `VALIDATED_KNOWLEDGE.md`, `FAILED_EXPERIMENTS.md`,
  `METHODOLOGY.md`, `EXPERIMENT_BACKLOG.md`, `CHANGELOG.md`.

## Running things

```
cd tva-antenna
PYTHONPATH=src python3 -m tva.gated_vs_chu_experiment
python3 tests/test_chu_limit.py
python3 tests/test_gated_resonator.py
```

No external dependencies beyond `numpy`.

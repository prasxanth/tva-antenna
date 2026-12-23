# Changelog

Research-state files: RESEARCH_OBJECTIVE.md, HYPOTHESES.md,
VALIDATED_KNOWLEDGE.md, FAILED_EXPERIMENTS.md, METHODOLOGY.md,
EXPERIMENT_BACKLOG.md. Directories: src/tva/ (code), tests/.

## 2026-12-23 -- Project start: H1 confirmed (V1)
Set up the RSI protocol structure for this new project (sibling to
`../sem-ai/`), picking up idea #3 from the Baum brainstorm list
(time-varying/switched-energy small antennas beyond the Chu limit).
Implemented the Chu/McLean static baseline and a gated-resonator
circuit model, ran the first experiment (V1): gating a Chu-bound
resonator's energy release genuinely widens radiated bandwidth beyond
the same structure's natural linewidth, on a clean tradeoff curve
against radiated-energy efficiency. Caught and fixed a bandwidth-
definition mismatch along the way (recorded as M1). H1 confirmed.

## 2026-12-23 -- H2 confirmed (V2): PPM-via-gating beats static CW
Tested whether V1's bandwidth gain translates into a higher
information rate via burst-position keying. Derived a closed-form,
ka-independent comparison (Chu's FBW*Q product is a universal
constant) between PPM-via-gating and binary CW modulation at matched
power. A naive radiated-power-matched comparison wrongly suggested
unbounded gains from ever-shorter gates (missing V1's efficiency
cost); the honest consumed-power-matched comparison shows a genuine
finite optimum gate duration and a real 3-12x bits/sec advantage for
PPM, growing with how power-constrained the link is. Recorded the
"unbounded gain = missing cost" lesson as M2.

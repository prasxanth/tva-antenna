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
cost); the consumed-power-matched comparison shows a genuine
finite optimum gate duration and a real 3-12x bits/sec advantage for
PPM, growing with how power-constrained the link is. Recorded the
"unbounded gain = missing cost" lesson as M2.

## 2026-12-23 -- V3: M-ary static baseline, PPM's advantage holds
Checked whether V2's binary static baseline was unfairly weak.
Added M-ary PSK (standard textbook symbol-energy-vs-M scaling) and
re-optimized the static comparison. PPM's advantage narrows in the
bandwidth-adjacent regime (where M=4 beats binary for the static
system) but stays fully intact, and still grows with power
constraint, in the regime that matters most for a tiny,
power-limited antenna, where binary turns out already optimal.

## 2026-12-23 -- V4: finite-risetime switch sensitivity, gain holds
Checked whether V1's bandwidth gain needs an unrealistically ideal
(instantaneous) switch. Modeled finite risetime via a raised-cosine
taper (built during V1, never exercised until now) and swept
risetime as a fraction of gate duration. Result: robust within ~25%
of the ideal value for risetimes up to half the gate; the gain does
not collapse for slower switches either, it grows further, since any
truncation or tapering of the decay broadens the spectrum.

## 2026-12-23 -- V5: energy recovery confirmed, closes original backlog
Modeled a recovery circuit of efficiency rho that recycles a gated
shot's undischarged energy for the next shot, generalizing V2's
formula (rho=0 reproduces V2 exactly). Result: monotonic improvement
at every (rho, power-budget) point tested, up to 3.7x over V2's
no-recovery optimum at near-perfect recovery, with the optimal gate
shrinking as recovery improves. Closes out every item in the
original backlog. Added 4 new follow-up items for the next stretch
of work.

## 2026-12-23 -- V6: bounds V5's recovery gains to small-ka structures
Checked whether V5's recovery-boosted optimal gate durations are
physically realizable (multi-cycle) or fall into V1's flagged
sub-cycle regime, for the 5 ka values V1 tested. Small-ka (high-Q)
structures stay comfortably multi-cycle at every tested condition.
Larger ka (>=0.3) at high recovery efficiency crosses into sub-cycle
territory, outside this project's assumed switch model -- bounds
which structures can realize V5's most dramatic numbers without
reversing V5's underlying bits/sec math.

## 2026-12-23 -- V7: ka-independence identity checked against real code
Verified V2's "B_chu*tau_amp is ka-independent" identity directly
against chu_limit.py and gated_resonator.py (not just the paper
algebra it was derived from), across a 200x ka range. Confirmed to
machine precision; no implementation drift found between the two
modules. Low standalone significance, now a permanent regression
test.

## 2026-12-23 -- V8: bandwidth-threshold sensitivity, shape holds
Checked whether V1's tradeoff shape is an artifact of the 90%-power
bandwidth threshold used throughout V1-V4. Reran at 50% and 99%
power too. Qualitative shape holds at every threshold, with expected
numeric differences; one minor non-monotonicity in
the 90%-vs-99% ordering at very short gates.

## 2026-12-23 -- V9: realistic recovery circuit, benefit degrades gracefully
Modeled a recovery circuit with a fixed loss (effective efficiency
depends on gate duration, unlike V5's idealized gate-independent
rho). V5's benefit shrinks smoothly as circuit losses grow -- even
10% fixed loss retains 79-87% of the idealized gain -- and never
collapses below V2's no-recovery baseline, since the optimizer can
fall back to not using recovery once it stops being worthwhile.
Closes out the V5/V6 follow-up thread with a complete, consistent
picture: recovery survives both realism checks (sub-cycle
feasibility, circuit losses) without reversing.

## 2026-12-27 -- Paper: added figures for every table, concept, and the V1-V9 flow
Added `paper/figures/make_figures.py`, which regenerates every plot
directly from the project's own simulation code (chu_limit.py,
gated_resonator.py, and each experiment module) -- no numbers are
hand-copied from the paper's tables. Added a figure alongside every
table (V1-V9), two background figures (the static Chu/McLean curves;
the gating mechanism and its efficiency cost), and a full-page flow
diagram tracing the research process from the two foundational
modules through the two rejected approaches (M1, M2) to all nine
findings and the discussion. No numerical results changed; this is
presentation only.

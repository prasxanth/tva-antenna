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

A companion paper is available at `paper/paper.pdf`, covering all 9
findings with full derivations and data tables, written in the same
plain-language style as `ELI5.md`.

**New to this project or not an antenna engineer?** Read
[`ELI5.md`](ELI5.md) first — a plain-language walkthrough of the
question and all 9 findings, no jargon required.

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

**V2 (confirmed):** does the V1 bandwidth gain translate into a
higher *information* rate? Burst-position keying (PPM) on the gated
resonator beats plain binary CW modulation of the same structure by
3-12x in bits/sec at a matched power budget -- but only once V1's
own radiated-energy inefficiency is honestly priced in (the naive
version, which ignores that cost, wrongly suggests "shorter gates
are always better, without limit," which was the tell that a cost
was missing -- see `METHODOLOGY.md` M2). With the cost included,
there's a genuine finite optimum gate duration, and the advantage
grows as the link becomes more power-constrained. A byproduct
finding: the whole comparison turns out to be ka-independent (Chu's
own FBW*Q product is a universal constant), so no sweep over
electrical size was even needed for this result.

**V3 (confirmed):** does PPM's advantage survive a fairer static
baseline? Added an M-ary (M-PSK) static CW baseline using the
standard textbook symbol-energy-vs-constellation-size scaling.
Result: PPM's advantage narrows (to ~2-3x) only in the regime
closest to bandwidth-limited, where higher-order PSK genuinely helps
the static system; once the link is meaningfully power-constrained
-- the regime that matters most for a physically tiny, power-limited
antenna -- binary turns out to already be the optimal static choice,
and PPM's full 3-12x advantage from V2 stands unchanged.

**V4 (confirmed):** does V1's bandwidth gain need an unrealistically
ideal (instantaneous) switch? Modeled a finite-risetime switch via a
raised-cosine taper and swept risetime as a fraction of the gate
duration. The gain is robust -- within ~25% of the ideal value for
risetimes up to half the gate duration -- and doesn't collapse even
for much slower switches; it grows further instead, since any
truncation or gradual tapering of the decay broadens the spectrum,
not just a perfectly sharp cutoff.

**V5 (confirmed):** does recovering a gated shot's undischarged
energy for reuse on the next shot help? Modeled a recovery circuit
of efficiency rho and generalized V2's formula. Recovery
monotonically improves bits/sec at every (rho, power-budget) point
tested -- up to 3.7x over V2's no-recovery result at near-perfect
recovery -- and shifts the optimal gate duration shorter as recovery
improves. This closes out the original backlog: every item now has
a definite, quantified answer, none reversed by a later check.

**V6 (confirmed, bounding):** is V5's recovery-boosted optimal gate
physically realizable, or does it quietly cross into V1's flagged
sub-cycle-switching regime? Checked the RF-cycle count at V5's
optimum across V1's 5 electrical sizes. Small-ka (high-Q) structures
stay comfortably multi-cycle at every tested condition, so V5's full
benefit is realizable there. For larger ka (>=0.3) at high recovery
efficiency, the recovery-optimal gate IS sub-cycle -- outside this
project's assumed switch model -- bounding which physical structures
can actually realize V5's most dramatic numbers.

**V7 (confirmed):** checked V2's "B_chu*tau_amp is ka-independent"
identity directly against the real code across a 200x ka range (not
just the paper algebra it was originally derived from) -- confirmed
to machine precision, no implementation drift found between
`chu_limit.py` and `gated_resonator.py`.

**V8 (confirmed):** is V1's tradeoff shape an artifact of the
specific 90%-power bandwidth threshold? Reran the core sweep at 50%
and 99% power too. The qualitative shape (bandwidth grows
monotonically and substantially as the gate shortens) holds at every
threshold, with the expected numeric differences (a narrower
reference band is proportionally more sensitive to the same
broadening). Minor caveat: the 90%-vs-99% ordering isn't monotonic
across the whole gate range.

**V9 (confirmed, bounding):** does a more realistic recovery circuit
(with its own fixed loss, rather than V5's idealized gate-
independent efficiency) erode the recovery benefit? Modeled an
effective efficiency that depends on gate duration through a fixed
loss term. The benefit degrades gracefully -- even a 10% fixed loss
retains 79-87% of V5's idealized gain -- and never collapses below
V2's no-recovery baseline, since the model can always fall back to
not using recovery once it stops being worthwhile.

## Project layout

- `src/tva/chu_limit.py` -- static Chu/McLean bound (textbook
  physics, the yardstick).
- `src/tva/gated_resonator.py` -- the gated-release circuit model
  (RLC ring-down, truncated by a switch; spectrum and
  radiated-energy-fraction analysis).
- `src/tva/gated_vs_chu_experiment.py` -- V1's experiment script.
- `src/tva/switch_timing_information_rate_experiment.py` -- V2's
  experiment script (bits/sec comparison).
- `src/tva/mary_static_baseline_experiment.py` -- V3's experiment
  script (fairer M-ary static baseline).
- `src/tva/jitter_sensitivity_experiment.py` -- V4's experiment
  script (finite-risetime switch sensitivity).
- `src/tva/efficiency_recovery_experiment.py` -- V5's experiment
  script (energy-recovery circuits).
- `src/tva/recovery_subcycle_feasibility_experiment.py` -- V6's
  experiment script (sub-cycle feasibility check).
- `src/tva/ka_independence_check_experiment.py` -- V7's experiment
  script (code-level ka-independence check).
- `src/tva/bandwidth_metric_sensitivity_experiment.py` -- V8's
  experiment script (50%/99% power threshold check).
- `src/tva/realistic_recovery_circuit_experiment.py` -- V9's
  experiment script (fixed-loss recovery circuit model).
- `tests/` -- regression tests for all physics/experiment modules.
- Research-state files: `RESEARCH_OBJECTIVE.md`, `HYPOTHESES.md`,
  `VALIDATED_KNOWLEDGE.md`, `FAILED_EXPERIMENTS.md`,
  `METHODOLOGY.md`, `EXPERIMENT_BACKLOG.md`, `CHANGELOG.md`.

## Running things

```
cd tva-antenna
PYTHONPATH=src python3 -m tva.gated_vs_chu_experiment
PYTHONPATH=src python3 -m tva.switch_timing_information_rate_experiment
python3 tests/test_chu_limit.py
python3 tests/test_gated_resonator.py
python3 tests/test_switch_timing_information_rate.py
```

No external dependencies beyond `numpy`.

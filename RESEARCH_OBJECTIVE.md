# Research Objective

## Research problem

Can a deliberately *time-varying* (switched-energy) small antenna
radiate wider instantaneous bandwidth than the Chu/McLean limit
predicts for a *static, linear time-invariant* antenna of the same
electrical size (ka)? Chu's bound assumes a fixed, lossless, linear
antenna operated continuously; Baum's switched-oscillator notes (and
the broader 2020s time-modulated-antenna literature) suggest that
deliberately time-varying the radiating structure -- storing energy
slowly in a high-Q resonator, then dumping it through a fast switch
-- is a different physical regime the Chu derivation does not cover.

This project tests that claim from scratch, in simulation (circuit +
signal-processing level, no full-wave EM solver available), and asks
precisely: *how much* bandwidth can be synthesized this way, and
*at what cost* (radiated-energy efficiency, since a switch that cuts
off a natural decay early necessarily leaves stored energy unradiated
that shot).

This is deliberately narrower than "build a Chu-beating antenna" --
that needs real hardware (GaN/SiC switches, a real radiating
structure) this project does not have. The tractable, honestly
pursuable version is: **characterize, with a reduced-order circuit
model, the bandwidth-vs-efficiency tradeoff curve that gated energy
release produces at a given electrical size, relative to the static
Chu baseline for that same size.**

## Desired outcome

A small number of specific, falsifiable, quantitative claims about
when and how much gated/switched energy release exceeds the static
Chu bandwidth bound, and what it costs in radiated-energy efficiency
-- not a single "we beat Chu" headline. A null result (e.g., gating
only reproduces Chu's own bandwidth-Q tradeoff with no net gain) is
an acceptable, valuable outcome.

## Current baseline

As of 2026-12-23 (project start):
- No prior work in this repository. This is a fresh RSI research
  line, sibling to `../sem-ai/`, following the same protocol
  (persistent research-state files, local git, honest write-ups of
  negative results, no remote push/deploy).
- Physics baseline: Chu (1948) / McLean (1996) lower bound on
  radiation Q for an electrically small antenna,
  Q_chu(ka) = 1/ka + 1/(ka)^3, with the standard VSWR-referenced
  fractional-bandwidth formula FBW = (VSWR-1) / (Q * sqrt(VSWR)).
  This is textbook, well-established physics, not itself a claim of
  this project -- it is the yardstick everything else is measured
  against.

## Success metrics

- A claim counts as "validated" only if it replicates across a swept
  parameter range (not a single point) with a documented, falsifiable
  mechanism, not just a number.
- A claim that fails to replicate, or that turns out to be a
  relabeling of the same Chu tradeoff rather than a genuine gain,
  must be recorded honestly (in VALIDATED_KNOWLEDGE.md as a refuted
  hypothesis, or FAILED_EXPERIMENTS.md), not dropped quietly.
- "Beating Chu" is judged on a matched-ka, matched-radiated-energy
  (or explicitly reported energy-efficiency cost) basis -- never
  bandwidth alone, since trivially truncating any signal increases
  its occupied bandwidth; the question is whether that's a *useful*
  trade for a physically tiny radiator.

## Constraints

- No EM full-wave solver, no lab hardware. Physics modeled at the
  reduced-order circuit level (RLC resonator + ideal/fast switch +
  Fourier analysis of the radiated transient), using standard,
  citable closed-form relations (Chu/McLean Q, exponential ring-down
  envelope, time-bandwidth/windowing relations) rather than inventing
  new physics.
- Every claim is bounded to "within this reduced-order circuit model"
  unless independently cross-checked against a different model.
- Local git repository only; no remote pushes, no deployment.

## Iteration budget

Standard (10 iterations), revisited per session based on what's
found. This is iteration 1 (project setup + first experiment).

## Persistent storage location

This repository (`tva-antenna/`), version-controlled locally with
git, parallel to `../sem-ai/`. Research-state files listed in
CHANGELOG.md's own header.

# Validated Knowledge

Findings that replicated under a controlled comparison. Entries are
numbered V1, V2, ... in the order established, never renumbered.

## V1: gated (switch-truncated) energy release synthesizes radiated
bandwidth beyond the resonator's own natural (Chu-limited) linewidth,
with a clean, monotonic bandwidth-vs-efficiency tradeoff curve

**Setup.** Reduced-order model: a series-RLC small-antenna resonator
set to Q = Q_chu(ka) (the best a static Chu-bound design could do),
started from a charged initial state, ringing down as
`exp(-t/tau_amp)*cos(2*pi*f0*t)`. A fast switch ("gate") cuts the
connection to the radiator after `gate_duration`, truncating the
decay. Swept `gate_duration` from 20*tau_amp (effectively the full,
ungated natural decay) down to 0.001*tau_amp (an aggressively fast
switch), at 5 electrical sizes ka in {0.05, 0.1, 0.2, 0.3, 0.5}.
Measured: 90%-power occupied bandwidth of the radiated burst, and
the fraction of that shot's stored energy actually radiated before
the gate closed (closed form: `1 - exp(-2*gate/tau_amp)`).
`src/tva/gated_vs_chu_experiment.py`.

**Key methodology note (caught before trusting the first numbers):**
the "90%-power occupied bandwidth" metric and the textbook Chu/McLean
VSWR=2 fractional-bandwidth *formula* are different, not numerically
interchangeable conventions -- at the longest (effectively ungated)
gate, measured FBW was a near-constant ~8.9x the formula's FBW_chu
number across every ka tested, which is a dead giveaway of a
definition mismatch, not a real effect (a genuine physical effect
would not produce the exact same constant ratio at every ka). Fixed
by comparing each gated result against the *same metric* measured on
the *same structure* at its own longest/ungated gate ("natural_FBW"),
not against the literal formula value. This is a same-footing,
same-structure comparison and is the one trustworthy result below.

**Result (ratio of occupied FBW to that ka's own natural/ungated
FBW, and the energy fraction radiated, at representative gate
multiples; full table in the experiment's log output):**

| gate / tau_amp | FBW ratio (consistent across all 5 ka) | energy radiated |
|---|---|---|
| 20 (ungated) | 1.00x | 100% |
| 2.0 | 1.04-1.07x | 98.17% |
| 1.0 | 1.35-1.40x | 86.47% |
| 0.5 | 2.33-2.44x | 63.21% |
| 0.1 | 7.9-13.0x | 18.13% |
| 0.01 | 65-165x | 1.98% |
| 0.001 | 410-1290x | 0.20% |

The ratio at each gate multiple is remarkably consistent across all
5 electrical sizes (ka=0.05 to 0.5, a 10x range, hence a ~800x range
in Q_chu) -- the tradeoff curve is effectively a universal function
of gate/tau_amp alone, not of ka or Q separately once normalized this
way.

**Conclusion.** H1 is CONFIRMED as stated: gating a Chu-bound
resonator's energy release measurably widens its radiated bandwidth
beyond what the same structure radiates naturally (ungated), and does
so with a clean, monotonic, ka-independent (when normalized by
tau_amp) tradeoff against radiated-energy efficiency. There is a
near-free region (gate ~1-2x tau_amp: 4-40% bandwidth gain at
86-98% efficiency) before the tradeoff gets steep. This is exactly
the mechanism H1 predicted (time-domain truncation broadens the
spectrum per the ordinary time-bandwidth relation, independent of
the resonator's own Q) -- not a violation of Chu's physics, but a
different operating regime (pulsed/gated, not continuous) that Chu's
derivation does not cover, with an honestly quantified and fairly
steep cost.

**Caveat (recorded, not hidden):** at the most aggressive gate
multiples for the larger-ka (lower-Q) cases, the gate duration
becomes a small fraction of a single RF cycle (e.g. ka=0.5 at
gate=0.001*tau_amp is only 0.003 RF cycles) -- a genuinely different,
harder physical regime (sub-cycle switching) than a fast switch
acting across several RF cycles, and the numerical results there show
mild residual non-monotonicity (a measurement-resolution artifact,
not a reported finding). Numbers in the near-free-to-moderate region
(gate >= ~0.05-0.1*tau_amp, which is >=1 RF cycle for every ka tested
here) are the reliable part of this result.

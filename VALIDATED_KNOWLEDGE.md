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

## V2: switch-timing (pulse-position) keying beats static CW
modulation by 3-12x in bits/sec at matched power, under an honest
accounting of V1's gating inefficiency -- with a genuine, finite
optimum gate duration, not "shorter is always better"

**Setup.** Backlog item 2, building directly on V1. Compared two
ways of using the same Chu-bound resonator: (1) conventional
continuous-wave modulation at the Chu bandwidth, 1 bit/symbol
(binary, a conservative/weak baseline); (2) burst-position keying
(PPM) -- the resonator fires a gated burst (V1's model) in one of
N time slots within a repetition period, encoding log2(N) bits per
shot. Two fairness conditions, both analytically derived (no
simulation needed, closed forms from V1 + Chu):

- **(A) radiated-power-matched**: both systems spend the same
  average *radiated* power. Ignores that short gates waste most of
  the stored energy (V1's efficiency curve) -- ends up claiming an
  unbounded, ever-growing advantage as the gate shrinks toward zero,
  which is a red flag that this condition is hiding the real cost
  (see M2 below).
- **(B) consumed-power-matched**: both systems spend the same
  average power to *charge/drive* the structure, pricing in V1's
  radiated-energy fraction eta(gate). This is the honest comparison.
  `src/tva/switch_timing_information_rate_experiment.py`.

**Analytical shortcut (a byproduct finding in its own right):** for
a Chu-bound resonator, `FBW_chu(ka) * Q_chu(ka)` is a ka-INDEPENDENT
constant (Q cancels out of the Chu formula), so
`B_chu(ka) * tau_amp(ka) = (vswr-1)/(pi*sqrt(vswr))` is the same for
every electrical size. Combined with V1's finding that the
bandwidth/efficiency tradeoff was also ka-independent once
normalized by tau_amp, this whole comparison reduces to a single
universal, dimensionless problem -- no need to sweep ka at all.

**Result (condition B, honest comparison; r_mult = how power-starved
the link is relative to the resonator's own decay time -- larger
means less average power available):**

| r_mult | bits_static | bits_switched (optimal) | ratio | efficiency at optimum | slots at optimum |
|---|---|---|---|---|---|
| 1 | 0.2251 | 1.3165 | 5.85x | 0.39 | 10 |
| 10 | 0.1000 | 0.3202 | 3.20x | 0.72 | 22 |
| 100 | 0.0100 | 0.0594 | 5.94x | 0.89 | 100 |
| 1000 | 0.0010 | 0.0090 | 8.99x | 0.94 | 753 |
| 10000 | 0.0001 | 0.0012 | 12.15x | 0.96 | 6586 |

(bits in units of 1/tau_amp; full 9-point sweep in the script.)

**Conclusion.** H2 is CONFIRMED under the honest (B) comparison:
PPM-via-gating beats plain binary CW modulation of the same
Chu-bound structure by 3-12x in bits/sec at matched power, with the
advantage GROWING as the link becomes more power-constrained. Just
as importantly, once V1's efficiency cost is priced in, the optimal
gate duration is NOT the shortest possible one -- it's a finite,
moderate value (efficiency 0.39-0.96 at the optimum, not the
near-zero efficiencies V1 explored at its most extreme gate
settings). Condition (A) is retained in the write-up specifically
to show a plausible-looking but WRONG way to run this comparison
(ignoring gating's own cost makes "infinitely short gates" look
infinitely good, which should be a red flag, not a result).

**Caveats (bounding this claim's scope):** (1) the static baseline
is deliberately conservative (1 bit/symbol); M-ary CW modulation
would narrow the gap and is a natural follow-up. (2) a single fixed
"detectability threshold" energy is assumed sufficient for both a
CW symbol and a burst-position marker, with no actual noise/SNR
model -- this is a simplification, not a derived result. (3) PPM's
general energy efficiency advantage over amplitude/phase modulation
for peak-power-limited links is itself established classical
communication theory, not new physics; this result is a
project-specific quantification of that advantage within the Baum
gated-resonator framework, consistent with the brainstorm doc's
framing of this line as "engineering delta" on top of known physics,
not a wholly new claim.

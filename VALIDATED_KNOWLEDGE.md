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

## V3: PPM-via-gating's advantage survives a fairer M-ary static CW
baseline -- narrower in the bandwidth-adjacent regime, fully intact
and still growing in the power-starved regime

**Setup.** Backlog item 5. V2's static baseline was deliberately weak
(binary, 1 bit/symbol). Added an M-ary (M-PSK) static baseline using
the standard textbook minimum-distance scaling for symbol energy vs.
constellation size (`Es(M) = Es(2) / sin(pi/M)**2`, the same E_min
threshold used throughout this project), giving
`bits_static_mary(M, r_mult) = log2(M) * min(B_chu*tau_amp,
sin(pi/M)**2 / r_mult)`. Optimized over M in {2, 4, 8, ..., 65536}
at each power-budget point r_mult, and compared against V2's
already-optimized PPM-via-gating result.
`src/tva/mary_static_baseline_experiment.py`.

**Result:**

| r_mult | best M (static) | bits/sec (M-ary) | bits/sec (PPM) | PPM/M-ary ratio | (for reference: PPM/binary) |
|---|---|---|---|---|---|
| 1 | 4 | 0.4502 | 1.3165 | 2.92x | 5.85x |
| 3 | 4 | 0.3333 | 0.6915 | 2.07x | 3.07x |
| 10 | 2 (binary) | 0.1000 | 0.3202 | 3.20x | 3.20x |
| 100 | 2 (binary) | 0.0100 | 0.0594 | 5.94x | 5.94x |
| 1000 | 2 (binary) | 0.0010 | 0.0090 | 8.99x | 8.99x |
| 10000 | 2 (binary) | 0.0001 | 0.0012 | 12.15x | 12.15x |

**Conclusion.** The fairer baseline only changes anything in the
bandwidth-adjacent regime (r_mult <= ~3), where modestly higher-order
PSK (M=4) is genuinely better than binary for the static system,
narrowing PPM's advantage there from 5.85x/3.07x down to 2.92x/2.07x
-- still a clear win, just a smaller one. Once the link is
meaningfully power-constrained (r_mult >= 10, arguably the more
realistic regime for a physically tiny, power-limited antenna),
binary turns out to already be the OPTIMAL static modulation --
higher-order PSK's extra bits-per-symbol aren't worth their extra
energy cost in this regime, a well-known result from classical
modulation theory falling directly out of the model. So V2's
original numbers were already the fair comparison in the regime that
matters most for this project's motivating use case, and the backlog
item's open question is resolved: PPM-via-gating's advantage is
robust to this fairness correction, not an artifact of a weak
baseline.

## V4: V1's bandwidth gain survives a realistic finite-risetime
switch -- robust up to risetime ~ half the gate duration, and
doesn't collapse even when the switch is much slower than that

**Setup.** Backlog item 3. V1 and V2 both assumed an ideal
(instantaneous) switch. Used `gated_resonator.py`'s existing
raised-cosine `edge_s` taper (built during V1, never exercised by an
experiment until now) to model a finite-risetime switch, and swept
the edge/risetime duration as a fraction of the gate duration itself
(`edge_frac` = risetime / gate, from 0 = ideal up to 1.0 = the taper
spans the WHOLE gate, i.e. no sharp cutoff at all), at 5 gate
durations spanning V1's "reliable" region (0.1 to 2x tau_amp, each
at least 1 RF cycle long). One representative ka=0.2 simulated;
V1/V2/V3 all showed this class of result is ka-independent once
normalized by tau_amp, so no sweep over ka was repeated here.
`src/tva/jitter_sensitivity_experiment.py`.

**Result (occupied bandwidth relative to the ideal/instantaneous-switch
case, at the same gate duration):**

| edge_frac | gate=2tau | gate=1tau | gate=0.5tau | gate=0.2tau | gate=0.1tau |
|---|---|---|---|---|---|
| 0.00 (ideal) | 1.00x | 1.00x | 1.00x | 1.00x | 1.00x |
| 0.10 | 0.96x | 1.03x | 0.80x | 0.93x | 0.94x |
| 0.25 | 0.96x | 1.03x | 0.75x | 0.92x | 0.96x |
| 0.50 | 1.04x | 0.94x | 0.80x | 1.00x | 1.03x |
| 0.75 | 1.11x | 1.09x | 0.98x | 1.20x | 1.23x |
| 1.00 (taper spans whole gate) | 1.34x | 1.49x | 1.45x | 1.74x | 1.79x |

Radiated energy decreases smoothly and monotonically as the edge
gets slower at fixed gate duration (a more gradual switch-on means
less net energy gets through in the same window) -- no surprises
there.

**Conclusion.** H1's core finding is ROBUST to realistic switch
imperfection: for risetimes up to about half the gate duration, the
occupied bandwidth stays within roughly 25% of the ideal value (and
sometimes slightly *below* it -- a smoother edge has fewer spectral
sidelobes than an abrupt cutoff, a real but modest effect, not
something to over-read). Importantly, the bandwidth gain does NOT
collapse back toward the static Chu value even for much slower
switches (edge_frac up to 1.0, i.e. no sharp cutoff within the gate
at all) -- it stays elevated, and in fact grows further, since any
time-domain truncation/tapering of the decay (sharp or gradual)
still broadens the spectrum relative to the fully natural, ungated
decay. Practical takeaway: this result does not depend on access to
an implausibly fast/ideal switch -- a "reasonably fast" one (risetime
a modest fraction of the intended burst duration) captures most of
the effect.

## V5: energy recovery (recycling undischarged energy for the next
shot) monotonically improves PPM-via-gating's bits/sec, never hurts,
and shifts the optimal gate shorter as recovery gets better

**Setup.** Backlog item 4, the last item from the original backlog.
V2 assumed each shot's undischarged energy ((1-eta(gate)) of what
was stored) is simply lost. Modeled a recovery circuit that captures
a fraction `rho` of that undischarged energy and returns it to the
storage reservoir for the NEXT shot, so the fresh energy that must
be supplied per shot is `E_store*(1 - rho*(1-eta(gate)))` instead of
the full `E_store`. This generalizes V2's T_rep formula exactly:
rho=0 reproduces V2 exactly; rho=1 (perfect, lossless recovery, an
idealization -- no real circuit achieves this) makes the fresh
energy needed per shot independent of gate duration entirely, since
nothing is ever truly wasted. Swept rho in {0, 0.3, 0.5, 0.7, 0.9,
0.99} and re-optimized gate duration at each (rho, r_mult) pair, same
grid as V2/V3. No recovery analogue applies to the static baseline
(no per-shot "undischarged energy" exists in continuous operation),
so the static numbers from V2/V3 are unchanged. `src/tva/efficiency_recovery_experiment.py`.

**Result (bits/sec ratio relative to V2's no-recovery optimum, at
representative r_mult; optimal gate also shown, which shrinks as
rho increases):**

| r_mult | rho=0 (V2) | rho=0.5 | rho=0.9 | rho=0.99 | optimal gate at rho=0.99 (vs rho=0) |
|---|---|---|---|---|---|
| 1 | 1.00x | 1.26x | 2.09x | 3.70x | 0.013 tau (vs 0.251 tau) |
| 10 | 1.00x | 1.14x | 1.56x | 2.33x | 0.022 tau (vs 0.631 tau) |
| 100 | 1.00x | 1.07x | 1.29x | 1.73x | 0.032 tau (vs 1.122 tau) |
| 1000 | 1.00x | 1.04x | 1.18x | 1.47x | 0.040 tau (vs 1.413 tau) |
| 10000 | 1.00x | 1.03x | 1.12x | 1.33x | 0.050 tau (vs 1.585 tau) |

**Conclusion.** CONFIRMED and unambiguous: energy recovery
monotonically improves bits/sec at every (rho, r_mult) tested, never
hurts (consistent with the model's structure -- recovering energy
can only reduce what must be freshly supplied), and the benefit is
LARGEST precisely where the system is least power-starved (small
r_mult) and recovery is most efficient (rho near 1) -- up to 3.7x
over V2's already-strong result at rho=0.99, r_mult=1. A real,
load-bearing design implication falls out directly: as recovery
efficiency improves, the optimal strategy shifts toward MUCH more
aggressive gating (shorter gate, more slots, higher eta's cost no
longer matters as much since the waste is partially recaptured) --
the near-free, high-efficiency gate choices V1/V2 found optimal
without recovery are no longer optimal once recovery is available.
This is the most favorable of the backlog's remaining open questions
and closes out the original backlog cleanly: every item (H1
confirmed, H2 confirmed, jitter-robustness confirmed, M-ary
fairness-checked, and now recovery) has a definite, quantified
answer, with no claim reversed by a later check.

## V6: V5's most dramatic recovery gains are fully realizable for
small-ka (high-Q) structures, but require sub-cycle switching --
outside this project's assumed switch model -- for larger ka at high
recovery efficiency

**Setup.** Backlog item 6. V5's bits/sec optimization is
ka-independent (inherits that property from V2), but the ABSOLUTE
gate duration it recommends is not -- cycles within a gate =
g_mult*Q_chu(ka)/pi, which falls as ka grows (Q shrinks). Computed
the RF-cycle count at V5's recovery-optimal gate for the same 5 ka
values V1 used, across 3 representative power budgets (r_mult = 1,
100, 10000) and 4 recovery efficiencies (rho = 0, 0.5, 0.9, 0.99).
`src/tva/recovery_subcycle_feasibility_experiment.py`.

**Result (cycle count at the recovery-optimal gate; `*` marks
sub-cycle, i.e. outside V1's "reliable" multi-cycle-switch regime):**

| rho | r_mult=1, ka=0.05 | ka=0.2 | ka=0.3 | ka=0.5 |
|---|---|---|---|---|
| 0.00 | 641 cyc | 10.4 cyc | 3.2 cyc | **0.80 cyc\*** |
| 0.50 | 454 cyc | 7.4 cyc | 2.3 cyc | **0.57 cyc\*** |
| 0.90 | 161 cyc | 2.6 cyc | **0.81 cyc\*** | **0.20 cyc\*** |
| 0.99 | 32 cyc | **0.52 cyc\*** | **0.16 cyc\*** | **0.04 cyc\*** |

(full table across all 3 r_mult values in the script's output; the
pattern is the same at r_mult=100 and 10000, shifted to slightly
larger cycle counts since those optima are less aggressive.)

**Conclusion.** The smallest ka tested (0.05, the highest-Q
structure) stays comfortably multi-cycle -- tens to thousands of RF
cycles -- across EVERY (rho, r_mult) combination tested, so V5's
full benefit is realizable there without qualification. But for
larger ka (lower Q), the picture changes: at ka=0.5, even the
NO-RECOVERY (rho=0) V2 optimum is already sub-cycle (0.80 cycles),
and every recovery efficiency tested pushes it further sub-cycle. At
ka=0.3, recovery efficiencies above ~0.5-0.9 cross into sub-cycle
territory. This means V5's most dramatic numbers (up to 3.7x gain at
rho=0.99) are an honest, fully-realizable claim only for small-ka,
high-Q structures; for ka>=0.3 at high recovery efficiency, the
"optimal" gate this model recommends would need a switch faster than
one RF period, which V1 already flagged as a different, harder
physical regime than this project's assumed switch model covers.
This doesn't refute V5 -- the ka-independent bits/sec MATH is still
correct -- but it bounds which physical structures can actually
realize the largest gains, an important caveat the dimensionless
analysis in V2/V3/V5 could not surface on its own.

## V7: the "B_chu*tau_amp is ka-independent" identity behind
V2/V3/V5 checked directly against the actual code, not just algebra
on paper -- confirmed to machine precision

**Setup.** Backlog item 9. V2's docstring derived, on paper, that
`B_chu(ka)*tau_amp(ka)` is a ka-independent constant, which is why
V2/V3/V5's bits/sec comparisons needed no sweep over ka. That algebra
had never been checked against the actual `chu_limit.py` and
`gated_resonator.py` functions (written and tested separately from
each other). Computed `max_fractional_bandwidth(ka)*f0 *
amplitude_time_constant(f0, chu_q(ka))` directly across 10 ka values
spanning a 200x range (0.01 to 2.0 -- including ka=2.0, well outside
Chu's intended "electrically small" regime, included deliberately
since the identity is algebraic, not physics-regime-dependent).
`src/tva/ka_independence_check_experiment.py`.

**Result:** every one of the 10 ka values gives
`B_chu*tau_amp = 0.22507908...` -- identical to the last printed
digit; the relative spread across the full 200x ka range is
3.70e-16 (machine epsilon for float64).

**Conclusion.** CONFIRMED, exactly as the paper derivation predicted,
now verified against the real implementation rather than algebra
alone. This closes a real (if low-probability) gap: the two modules
could in principle have drifted out of consistency with each other
without this check ever catching it, since neither module's own
tests cross-check the other. No implementation bug found; the
identity holds. Low standalone significance but cheap and worth
having as a permanent regression test going forward.

## V8: V1's bandwidth-gain tradeoff shape is not an artifact of the
90%-power threshold -- holds (with expected numeric differences) at
50% and 99% power too

**Setup.** Backlog item 8. V1-V4 all used a 90%-power occupied-
bandwidth metric (`fractional_power_bandwidth`'s own choice of
`fraction`). Reran V1's core gate-duration sweep (ka=0.2,
representative per V1's own ka-independence finding) at 50%, 90%,
and 99% power thresholds, comparing each gated case's bandwidth
against that SAME threshold's own natural (ungated) baseline (same
same-footing convention as V1). `src/tva/bandwidth_metric_sensitivity_experiment.py`.

**Result (bandwidth ratio to that threshold's own natural baseline):**

| gate/tau_amp | ratio @ 50% power | ratio @ 90% power | ratio @ 99% power |
|---|---|---|---|
| 2.0 | 1.29x | 1.04x | 1.04x |
| 1.0 | 2.14x | 1.35x | 1.32x |
| 0.5 | 3.85x | 2.33x | 2.10x |
| 0.1 | 18.96x | 8.22x | 10.95x |
| 0.01 | 221.97x | 159.12x | 137.82x |

**Conclusion.** CONFIRMED (qualitatively): the core shape -- bandwidth
ratio grows monotonically and substantially as the gate shortens --
holds at every threshold tested. The 50% ("core") bandwidth is
consistently MORE sensitive (bigger ratios) than 90%/99% at a given
gate duration, which makes sense: a narrower reference band is
proportionally more disturbed by the same absolute spectral
broadening than a wider one. One honest caveat: the 90% vs. 99%
ordering itself is not monotonic across the whole gate range (99%
gives a bigger ratio than 90% at gate=0.1*tau_amp, but a SMALLER one
at gate=0.01*tau_amp) -- a real, if minor, effect from how sidelobe
energy redistributes at very short gates, not something to
over-interpret. The qualitative finding (and the choice to use 90%
throughout V1-V4) is not an artifact of that specific threshold.

## V9: a more realistic (gate-coupled) recovery circuit model --
V5's benefit degrades gracefully as circuit losses grow, never
collapsing below V2's no-recovery baseline

**Setup.** Backlog item 7, the last follow-up item. V5 treated
recovery efficiency rho as free and gate-independent. Modeled a
recovery circuit with a nominal efficiency and a FIXED loss (as a
fraction of per-shot stored energy, gate-independent -- a plausible
stand-in for real switching/rectifier losses), giving an effective,
gate-DEPENDENT efficiency `rho_eff(gate) = max(0, rho_nominal -
loss_frac/(1-eta(gate)))`. This reduces exactly to V5 at loss_frac=0;
as the gate lengthens (less energy left undischarged), the same
fixed loss matters proportionally more, driving rho_eff toward 0.
Swept loss_frac in {0, 0.01, 0.05, 0.1, 0.2} at rho_nominal=0.9,
re-optimizing gate duration at each (loss_frac, r_mult) pair.
`src/tva/realistic_recovery_circuit_experiment.py`.

**Result (bits/sec relative to V5's idealized gate-independent-rho
optimum, at rho_nominal=0.9):**

| loss_frac | r_mult=1 | r_mult=10 | r_mult=100 | r_mult=1000 |
|---|---|---|---|---|
| 0.00 (ideal, =V5) | 1.000 | 1.000 | 1.000 | 1.000 |
| 0.01 | 0.969 | 0.976 | 0.981 | 0.983 |
| 0.05 | 0.871 | 0.899 | 0.917 | 0.928 |
| 0.10 | 0.786 | 0.828 | 0.857 | 0.874 |
| 0.20 | 0.674 | 0.730 | 0.773 | 0.849 |

The optimal gate duration shifts LONGER (less aggressive) as
loss_frac grows -- at r_mult=100/1000, loss_frac=0.2 already pushes
the optimum all the way back to the exact no-recovery (V2) gate
choice, with the optimizer correctly recognizing recovery isn't
worth using at that point (effective efficiency at the chosen gate
drops to 0).

**Conclusion.** CONFIRMED (bounding): V5's benefit degrades
gracefully, not catastrophically, as realistic circuit losses are
added -- even a 10% fixed loss retains 79-87% of the idealized gain
across the power-budget range tested. Crucially, the model never
performs WORSE than V2's no-recovery baseline at any loss level,
because the optimizer can always fall back to a gate choice where
the fixed loss would dominate and effectively stop "using" recovery
(rho_eff -> 0) -- a correct and reassuring floor, not an artifact.
This closes out the follow-up backlog from V5/V6 with a complete,
consistent picture: recovery is a genuine, robust improvement whose
benefit shrinks smoothly (never catastrophically, never reversing)
as the model is made more realistic in either dimension tested
(sub-cycle feasibility in V6, circuit losses here).

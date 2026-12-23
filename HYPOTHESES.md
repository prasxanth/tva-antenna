# Open Hypotheses

## H1. Gated (switch-truncated) energy release from a high-Q small
resonator synthesizes instantaneous radiated bandwidth beyond the
static Chu/McLean limit for the same ka, at a quantifiable
radiated-energy-efficiency cost.

**Mechanism claimed:** a static antenna's bandwidth is set by how
long its stored energy takes to decay (Q), via the Fourier transform
of an exponentially-decaying sinusoid. If a fast switch forcibly cuts
that decay short (truncates/windows it in time well before it would
naturally finish decaying), the emitted waveform's spectrum broadens
by the standard time-bandwidth/windowing relation, independent of
the resonator's own Q. This broadening should be measurable and
should trade off against radiated energy (truncating early means
some of the shot's stored energy is not radiated that shot).

**Falsification:** if the gated bandwidth, measured at matched
radiated energy (not just matched time), never exceeds the static
Chu bound -- i.e. if accounting for efficiency erases the apparent
gain -- H1 is refuted as stated and the effect is just a relabeling
of the same physics.

**Status:** CONFIRMED (V1). Gating a Chu-bound resonator's energy
release widens its radiated bandwidth beyond the same structure's own
natural (ungated) linewidth, on a clean, ka-independent (when
normalized by tau_amp) tradeoff curve against radiated-energy
efficiency: near-free gains near gate~1-2x tau_amp (4-40% wider at
86-98% efficiency), steep costs further out (100s-1000x wider at
<2% efficiency). See VALIDATED_KNOWLEDGE.md V1 for the full table and
a caveat about the sub-cycle-switching regime at the most aggressive
gate durations for lower-Q (larger ka) cases.

## H2. Burst-position (switch-timing) keying on a gated Chu-bound
resonator delivers more bits/sec than conventional (1-bit/symbol)
continuous-wave modulation of the same structure, at a matched
average power budget.

**Mechanism claimed:** positional information (which of N time slots
a burst occupies) is "free" in the sense that it doesn't cost
additional radiated energy beyond what's needed to make the burst
itself detectable -- so a power-starved link can get log2(N) bits
per energy-expenditure event instead of 1, as long as timing
resolution (set by how short the gate/burst can be made) allows many
slots per repetition period.

**Falsification:** if accounting honestly for V1's radiated-energy
inefficiency (short gates waste most of the stored energy, so more
total energy must be consumed per shot to hit the same *radiated*
energy target) erases the gain -- i.e. if the CONSUMED-power-matched
comparison (not just the radiated-power-matched one) shows no
advantage -- H2 is refuted as stated.

**Status:** CONFIRMED (V2), under the honest consumed-power-matched
comparison -- see VALIDATED_KNOWLEDGE.md V2.

## H3. Recovering a fraction of a gated shot's undischarged energy
for reuse on the next shot improves PPM-via-gating's achievable
bits/sec, and does so more as recovery efficiency improves, without
ever making things worse.

**Mechanism claimed:** V2's consumed-power-matched comparison charges
the full per-shot stored energy as a fresh cost every shot. If some
of what would otherwise be wasted (the undischarged fraction left
over from an early-gated shot) is instead captured and reused, less
fresh energy is needed per shot for the same radiated-energy target,
which should relax the tradeoff and allow more aggressive (shorter)
gating to become worthwhile again.

**Falsification:** if accounting for a real recovery circuit's own
losses (rho < 1) erases the benefit at realistic efficiencies, or if
the optimal gate duration does NOT shift shorter as rho increases,
H3 is refuted as stated.

**Status:** CONFIRMED (V5) -- monotonic improvement at every
recovery efficiency and power-budget point tested, with the optimal
gate duration shifting shorter as recovery efficiency improves, as
predicted. See VALIDATED_KNOWLEDGE.md V5.

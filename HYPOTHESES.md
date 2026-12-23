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

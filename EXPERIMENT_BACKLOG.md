# Experiment Backlog

Open items, ranked loosely by priority. Updated as items are started,
closed, or superseded.

1. **DONE, CONFIRMED: H1 -- gated energy release vs. static Chu
   limit.** See V1. Gating widens radiated bandwidth beyond the same
   resonator's own natural (ungated) linewidth on a clean,
   ka-independent (normalized) tradeoff curve against
   radiated-energy efficiency. Near-free region near gate~1-2x
   tau_amp; steep costs beyond. Caveat: most aggressive gate
   multiples for larger-ka cases fall into a sub-cycle-switching
   regime, flagged as numerically less reliable.
2. **DONE, CONFIRMED: H2 -- switch-timing-coded information rate.**
   See V2. Under an honest consumed-power-matched comparison (pricing
   in V1's gating inefficiency), burst-position keying beats plain
   binary CW modulation by 3-12x in bits/sec at matched power, with
   a genuine finite optimum gate duration (not "shorter is always
   better" -- that was an artifact of the naive radiated-power-
   matched comparison, see M2). Follow-up: static baseline was
   deliberately conservative (1 bit/symbol); M-ary CW modulation
   would narrow the gap and is worth checking.
3. **DONE, CONFIRMED: jitter/switch-speed sensitivity.** See V4. H1's
   bandwidth gain is robust to a realistic finite-risetime switch --
   within ~25% of the ideal value for risetimes up to half the gate
   duration, and the gain does not collapse even for much slower
   switches (it grows further instead, since any truncation/tapering
   of the decay broadens the spectrum, not just a sharp cutoff).
4. **Efficiency recovery schemes.** Baum's notes mention energy
   recovery/recharge circuits. Could undischarged energy from an
   early-gated shot be recovered (not radiated, but not wasted
   either) for the next shot, improving the system-level (not
   per-shot) efficiency? Deferred -- needs H1's per-shot tradeoff
   curve first.
5. **DONE, CONFIRMED: M-ary static CW baseline for H2.** See V3.
   PPM-via-gating's advantage survives: narrows from ~3-6x to ~2-3x
   in the bandwidth-adjacent regime (where M=4 PSK beats binary for
   the static system), but is fully intact (and still growing, up to
   12x) once the link is meaningfully power-constrained, where binary
   turns out to already be the optimal static choice.

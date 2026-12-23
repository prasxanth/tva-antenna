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
3. **Jitter/switch-speed sensitivity.** How much of the bandwidth
   gain survives a realistic (non-ideal, finite-risetime) switch
   model instead of an instantaneous gate? Deferred until the ideal
   case is characterized.
4. **Efficiency recovery schemes.** Baum's notes mention energy
   recovery/recharge circuits. Could undischarged energy from an
   early-gated shot be recovered (not radiated, but not wasted
   either) for the next shot, improving the system-level (not
   per-shot) efficiency? Deferred -- needs H1's per-shot tradeoff
   curve first.
5. **M-ary static CW baseline for H2.** V2 used a deliberately weak
   (1 bit/symbol) static baseline. Redo with M-ary (QAM/PSK)
   modulation at the Chu bandwidth, same power budget, and check
   whether PPM-via-gating's 3-12x advantage survives, narrows, or
   disappears against a fairer baseline.

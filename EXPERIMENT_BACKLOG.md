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
2. **Switch-timing-coded information rate.** If H1 shows a genuine
   bandwidth-per-unit-energy gain from gating, the next question is
   whether that translates into a higher *information* rate via
   burst-position/burst-frequency keying (as the Baum notes suggest)
   -- i.e. does repeatedly gating the same resonator at different
   times encode more bits/sec than a continuously-modulated static
   antenna of the same ka and average power. Deferred until H1 has a
   clear quantitative answer.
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

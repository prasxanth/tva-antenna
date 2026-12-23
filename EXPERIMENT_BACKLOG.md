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
6. **Does V5's recovery-boosted optimal gate land in V1's flagged
   sub-cycle-switching regime?** V5 found the optimal gate shrinks a
   lot as recovery efficiency improves (down to 0.013*tau_amp at
   rho=0.99, r_mult=1) -- check against V1's per-ka RF-cycle count
   whether that optimum is still a physically meaningful "fast
   switch within several RF cycles" claim, or crosses into the
   numerically-flagged sub-cycle regime for some ka, which would
   bound how much of V5's benefit is actually realizable.
7. **Realistic (non-ideal) recovery circuit model.** V5 treated rho
   as a free, gate-independent parameter. A real recovery circuit
   likely has its own time cost (reducing how much of the inter-shot
   gap is available for the next charge) and/or an efficiency that
   itself depends on how much energy there is to recover (which
   varies with gate duration). Would a more realistic coupling
   between rho and gate duration change V5's "always recover as much
   as possible" conclusion?
8. **Sensitivity to the bandwidth-measurement convention.** V1-V4 all
   used a 90%-power occupied-bandwidth metric. Check whether the
   qualitative conclusions (near-free region near gate~1-2x tau_amp,
   ka-independence once normalized) are an artifact of that specific
   threshold by rerunning with 50% and 99% power thresholds.
9. **Explicit ka-dependence check for V2/V3/V5.** V2 proved the PPM
   information-rate comparison is analytically ka-independent (Chu's
   FBW*Q product is a universal constant); V5's recovery model builds
   directly on V2's formulas and should inherit that property, but
   this hasn't been explicitly verified -- a cheap confirmation,
   not expected to change anything.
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
4. **DONE, CONFIRMED: H3 -- efficiency recovery schemes.** See V5.
   Recovering undischarged energy monotonically improves
   PPM-via-gating's bits/sec at every recovery efficiency and
   power-budget point tested (up to 3.7x over V2's no-recovery
   result at rho=0.99, r_mult=1), and shifts the optimal gate
   duration shorter as recovery efficiency improves. This closes out
   the original backlog -- every item now has a definite, quantified
   answer.
5. **DONE, CONFIRMED: M-ary static CW baseline for H2.** See V3.
   PPM-via-gating's advantage survives: narrows from ~3-6x to ~2-3x
   in the bandwidth-adjacent regime (where M=4 PSK beats binary for
   the static system), but is fully intact (and still growing, up to
   12x) once the link is meaningfully power-constrained, where binary
   turns out to already be the optimal static choice.

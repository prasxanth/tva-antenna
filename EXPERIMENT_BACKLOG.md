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
6. **DONE, CONFIRMED (bounding): does V5's recovery-boosted optimal
   gate land in V1's flagged sub-cycle-switching regime?** See V6.
   Small-ka (high-Q) structures stay comfortably multi-cycle at every
   tested condition -- V5's full benefit is realizable there. For
   larger ka (>=0.3) at high recovery efficiency, the recovery-
   optimal gate crosses into sub-cycle territory, outside this
   project's assumed switch model -- bounds which structures can
   realize V5's most dramatic numbers.
7. **Realistic (non-ideal) recovery circuit model.** V5 treated rho
   as a free, gate-independent parameter. A real recovery circuit
   likely has its own time cost (reducing how much of the inter-shot
   gap is available for the next charge) and/or an efficiency that
   itself depends on how much energy there is to recover (which
   varies with gate duration). Would a more realistic coupling
   between rho and gate duration change V5's "always recover as much
   as possible" conclusion?
8. **DONE, CONFIRMED: sensitivity to the bandwidth-measurement
   convention.** See V8. The qualitative tradeoff shape (monotonic
   bandwidth growth as gate shortens) holds at 50% and 99% power
   thresholds too, not just 90%. Minor, honestly-noted caveat: the
   90%-vs-99% ordering isn't monotonic across the whole gate range
   (crosses over at very short gates) -- a real but minor effect.
9. **DONE, CONFIRMED: explicit ka-independence check for V2/V3/V5.**
   See V7. Checked the "B_chu*tau_amp is ka-independent" identity
   directly against the real code (not just paper algebra) across a
   200x ka range -- confirmed to machine precision. No implementation
   drift found between chu_limit.py and gated_resonator.py.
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

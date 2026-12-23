"""Backlog item 3: V1 and V2 assumed an IDEAL (instantaneous) switch --
the gate cuts off exactly at gate_duration with a zero-width edge.
A real switch has a finite risetime. How much of V1's bandwidth gain
survives once the cutoff itself takes a non-negligible fraction of
the gate duration to complete?

Uses gated_resonator.simulate_gated_decay's existing `edge_s`
parameter (a raised-cosine taper of that duration at the gate edge,
instead of an instantaneous cutoff) -- built in V1 but never
exercised by an experiment until now.

Both gate duration and edge (risetime) duration are swept as
fractions of the resonator's own amplitude decay time tau_amp, so
(as in V1/V2/V3) the result is ka-independent once normalized; one
representative ka is simulated and the normalization is noted, not
re-derived.
"""
from __future__ import annotations

import math

from tva.chu_limit import chu_q
from tva.gated_resonator import (
    amplitude_time_constant,
    simulate_gated_decay,
    spectrum,
    fractional_power_bandwidth,
)

F0_HZ = 1.0e8
KA = 0.2  # representative; V1 showed the normalized result is ka-independent
GATE_MULTS = [2.0, 1.0, 0.5, 0.2, 0.1]  # V1's "reliable" region (>=0.1*tau_amp, >=1 RF cycle)
EDGE_FRACS = [0.0, 0.1, 0.25, 0.5, 0.75, 1.0]  # edge duration as a fraction of the gate itself
POWER_FRACTION = 0.9


def radiated_energy(waveform, dt: float) -> float:
    """Numerically integrated radiated energy (proportional units)."""
    return float((waveform ** 2).sum()) * dt


def main():
    q = chu_q(KA)
    tau_amp = amplitude_time_constant(F0_HZ, q)
    total_duration = 25.0 * tau_amp
    fs_for_edge = 50.0 / (min(GATE_MULTS) * min([e for e in EDGE_FRACS if e > 0] or [0.1]) * tau_amp)
    fs = max(fs_for_edge, 10.0 * F0_HZ)

    print(f"=== Backlog item 3: finite-risetime switch sensitivity (ka={KA}, Q_chu={q:.2f}) ===")
    print("edge_frac = switch risetime / gate duration. edge_frac=0 reproduces V1's ideal case.\n")

    # Natural (ungated) baseline, same convention as V1.
    t_nat, wf_nat = simulate_gated_decay(F0_HZ, q, gate_duration_s=20 * tau_amp,
                                          total_duration_s=total_duration, sample_rate_hz=fs)
    freqs, mag_nat = spectrum(wf_nat, fs)
    natural_fbw = fractional_power_bandwidth(freqs, mag_nat, F0_HZ, fraction=POWER_FRACTION) / F0_HZ
    natural_energy = radiated_energy(wf_nat, 1.0 / fs)

    for g_mult in GATE_MULTS:
        gate = g_mult * tau_amp
        print(f"--- gate = {g_mult}*tau_amp ---")
        print(f"{'edge_frac':>10} {'occ_FBW':>10} {'ratio_to_natural':>18} {'energy_frac':>12} "
              f"{'ratio_to_ideal_bw':>18}")
        ideal_bw = None
        for e_frac in EDGE_FRACS:
            edge = e_frac * gate
            t, wf = simulate_gated_decay(F0_HZ, q, gate_duration_s=gate, total_duration_s=total_duration,
                                          sample_rate_hz=fs, edge_s=edge)
            freqs, mag = spectrum(wf, fs)
            occ_fbw = fractional_power_bandwidth(freqs, mag, F0_HZ, fraction=POWER_FRACTION) / F0_HZ
            energy_frac = radiated_energy(wf, 1.0 / fs) / natural_energy
            if ideal_bw is None:
                ideal_bw = occ_fbw  # edge_frac=0 case, listed first
            print(f"{e_frac:>10.2f} {occ_fbw:>10.5f} {occ_fbw/natural_fbw:>18.3f} "
                  f"{energy_frac:>12.4f} {occ_fbw/ideal_bw:>18.3f}")
        print()


if __name__ == "__main__":
    main()

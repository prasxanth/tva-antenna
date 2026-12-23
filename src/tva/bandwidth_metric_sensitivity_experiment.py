"""Backlog item 8: V1-V4 all used a 90%-power occupied-bandwidth
metric (fractional_power_bandwidth's default). Is the qualitative
shape of V1's tradeoff curve (near-free region near gate~1-2x
tau_amp, steep cost beyond) an artifact of that specific threshold?
Reruns V1's core sweep at 50% and 99% power thresholds and compares.
"""
from __future__ import annotations

from tva.chu_limit import chu_q
from tva.gated_resonator import (
    amplitude_time_constant,
    radiated_energy_fraction,
    simulate_gated_decay,
    spectrum,
    fractional_power_bandwidth,
)

F0_HZ = 1.0e8
KA = 0.2  # representative, per V1's own ka-independence finding
GATE_MULTS = [5.0, 2.0, 1.0, 0.5, 0.2, 0.1, 0.05, 0.02, 0.01]
THRESHOLDS = [0.5, 0.9, 0.99]


def main():
    q = chu_q(KA)
    tau_amp = amplitude_time_constant(F0_HZ, q)
    total_duration = 25.0 * tau_amp
    fs = max(50.0 / (min(GATE_MULTS) * tau_amp), 10.0 * F0_HZ)

    print(f"=== Backlog item 8: is V1's tradeoff shape an artifact of the 90%-power threshold? (ka={KA}) ===\n")

    natural_fbws = {}
    for thresh in THRESHOLDS:
        t_nat, wf_nat = simulate_gated_decay(F0_HZ, q, gate_duration_s=20 * tau_amp,
                                              total_duration_s=total_duration, sample_rate_hz=fs)
        freqs, mag_nat = spectrum(wf_nat, fs)
        natural_fbws[thresh] = fractional_power_bandwidth(freqs, mag_nat, F0_HZ, fraction=thresh) / F0_HZ

    print(f"{'gate/tau':>10} " + " ".join(f"ratio@{t:.0%}" for t in THRESHOLDS) + "   " +
          " ".join(f"energy_frac" for _ in [0]))
    for g_mult in GATE_MULTS:
        gate = g_mult * tau_amp
        t, wf = simulate_gated_decay(F0_HZ, q, gate_duration_s=gate, total_duration_s=total_duration,
                                      sample_rate_hz=fs)
        freqs, mag = spectrum(wf, fs)
        ratios = []
        for thresh in THRESHOLDS:
            occ_fbw = fractional_power_bandwidth(freqs, mag, F0_HZ, fraction=thresh) / F0_HZ
            ratios.append(occ_fbw / natural_fbws[thresh])
        energy_frac = radiated_energy_fraction(gate, tau_amp)
        print(f"{g_mult:>10.3f} " + " ".join(f"{r:>9.3f}" for r in ratios) + f"   {energy_frac:>10.4f}")


if __name__ == "__main__":
    main()

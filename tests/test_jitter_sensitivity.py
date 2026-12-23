"""Regression tests for jitter_sensitivity_experiment.py (mostly exercises
gated_resonator's edge_s path, which V1 built but never tested directly)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np

from tva.jitter_sensitivity_experiment import radiated_energy
from tva.gated_resonator import simulate_gated_decay, amplitude_time_constant

PASS = 0
FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f"FAILED: {name}")


def test_zero_edge_matches_abrupt_cutoff():
    f0, q = 1e8, 50.0
    tau = amplitude_time_constant(f0, q)
    fs = 100 * f0
    t1, wf_abrupt = simulate_gated_decay(f0, q, gate_duration_s=tau, total_duration_s=5 * tau, sample_rate_hz=fs)
    t2, wf_edge0 = simulate_gated_decay(f0, q, gate_duration_s=tau, total_duration_s=5 * tau,
                                         sample_rate_hz=fs, edge_s=0.0)
    check("edge_s=0.0 reproduces the abrupt-cutoff waveform exactly", np.allclose(wf_abrupt, wf_edge0))


def test_tapered_edge_is_continuous_not_abrupt():
    f0, q = 1e8, 50.0
    tau = amplitude_time_constant(f0, q)
    fs = 200 * f0
    gate = tau
    edge = 0.3 * gate
    t, wf = simulate_gated_decay(f0, q, gate_duration_s=gate, total_duration_s=3 * tau,
                                  sample_rate_hz=fs, edge_s=edge)
    idx_during_edge = np.argmin(np.abs(t - (gate - edge / 2)))
    check("waveform is nonzero partway through the taper (not an abrupt drop)",
          abs(wf[idx_during_edge]) > 1e-6)
    check("waveform is exactly zero well after the gate",
          np.allclose(wf[t > gate + 1e-15], 0.0))


def test_radiated_energy_decreases_with_slower_edge_at_fixed_gate():
    f0, q = 1e8, 100.0
    tau = amplitude_time_constant(f0, q)
    fs = 200 * f0
    gate = 0.5 * tau
    energies = []
    for edge_frac in (0.0, 0.5, 1.0):
        t, wf = simulate_gated_decay(f0, q, gate_duration_s=gate, total_duration_s=10 * tau,
                                      sample_rate_hz=fs, edge_s=edge_frac * gate)
        energies.append(radiated_energy(wf, 1.0 / fs))
    check("radiated energy decreases as the edge taper gets slower (more gradual onset)",
          energies[0] > energies[1] > energies[2])


if __name__ == "__main__":
    test_zero_edge_matches_abrupt_cutoff()
    test_tapered_edge_is_continuous_not_abrupt()
    test_radiated_energy_decreases_with_slower_edge_at_fixed_gate()
    print(f"{PASS} tests passed." if FAIL == 0 else f"{FAIL} tests FAILED, {PASS} passed.")
    sys.exit(1 if FAIL else 0)

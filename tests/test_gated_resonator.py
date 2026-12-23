"""Regression tests for gated_resonator.py."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np

from tva.gated_resonator import (
    amplitude_time_constant,
    radiated_energy_fraction,
    simulate_gated_decay,
    spectrum,
    fractional_power_bandwidth,
)

PASS = 0
FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f"FAILED: {name}")


def test_radiated_energy_fraction_bounds():
    tau = amplitude_time_constant(1e8, 50.0)
    check("near-zero gate radiates ~0 energy", radiated_energy_fraction(1e-12, tau) < 0.01)
    check("gate >> tau radiates ~all energy", radiated_energy_fraction(20 * tau, tau) > 0.999)
    check("energy fraction monotonic in gate duration",
          radiated_energy_fraction(tau, tau) > radiated_energy_fraction(0.1 * tau, tau))


def test_simulate_gated_decay_shape_and_zero_after_gate():
    f0, q = 1e8, 50.0
    tau = amplitude_time_constant(f0, q)
    t, wf = simulate_gated_decay(f0, q, gate_duration_s=2 * tau, total_duration_s=10 * tau,
                                  sample_rate_hz=50 * f0)
    check("waveform zero well after the gate", np.allclose(wf[t > 2 * tau + 1e-15], 0.0))
    check("waveform starts near unit amplitude", abs(wf[0] - 1.0) < 1e-6)


def test_shorter_gate_gives_wider_spectrum():
    f0, q = 1e8, 200.0
    tau = amplitude_time_constant(f0, q)
    fs = 50 * f0
    dur = 20 * tau

    t_long, wf_long = simulate_gated_decay(f0, q, gate_duration_s=10 * tau, total_duration_s=dur, sample_rate_hz=fs)
    t_short, wf_short = simulate_gated_decay(f0, q, gate_duration_s=0.05 * tau, total_duration_s=dur, sample_rate_hz=fs)

    freqs, mag_long = spectrum(wf_long, fs)
    _, mag_short = spectrum(wf_short, fs)

    bw_long = fractional_power_bandwidth(freqs, mag_long, f0, fraction=0.9)
    bw_short = fractional_power_bandwidth(freqs, mag_short, f0, fraction=0.9)

    check("a much-shorter gate produces much wider occupied bandwidth", bw_short > 5 * bw_long)


if __name__ == "__main__":
    test_radiated_energy_fraction_bounds()
    test_simulate_gated_decay_shape_and_zero_after_gate()
    test_shorter_gate_gives_wider_spectrum()
    print(f"{PASS} tests passed." if FAIL == 0 else f"{FAIL} tests FAILED, {PASS} passed.")
    sys.exit(1 if FAIL else 0)

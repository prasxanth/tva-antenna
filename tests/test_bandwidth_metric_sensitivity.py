"""Regression test for bandwidth_metric_sensitivity_experiment.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tva.chu_limit import chu_q
from tva.gated_resonator import amplitude_time_constant, simulate_gated_decay, spectrum, fractional_power_bandwidth
from tva.bandwidth_metric_sensitivity_experiment import F0_HZ, KA

PASS = 0
FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f"FAILED: {name}")


def test_bandwidth_gain_qualitative_shape_holds_at_every_threshold():
    q = chu_q(KA)
    tau_amp = amplitude_time_constant(F0_HZ, q)
    fs = max(50.0 / (0.01 * tau_amp), 10.0 * F0_HZ)
    total_duration = 25.0 * tau_amp

    t_nat, wf_nat = simulate_gated_decay(F0_HZ, q, gate_duration_s=20 * tau_amp,
                                          total_duration_s=total_duration, sample_rate_hz=fs)
    freqs, mag_nat = spectrum(wf_nat, fs)

    t_short, wf_short = simulate_gated_decay(F0_HZ, q, gate_duration_s=0.05 * tau_amp,
                                               total_duration_s=total_duration, sample_rate_hz=fs)
    _, mag_short = spectrum(wf_short, fs)

    for thresh in (0.5, 0.9, 0.99):
        natural = fractional_power_bandwidth(freqs, mag_nat, F0_HZ, fraction=thresh)
        short = fractional_power_bandwidth(freqs, mag_short, F0_HZ, fraction=thresh)
        check(f"a much-shorter gate widens bandwidth at threshold={thresh}", short > 5 * natural)


if __name__ == "__main__":
    test_bandwidth_gain_qualitative_shape_holds_at_every_threshold()
    print(f"{PASS} tests passed." if FAIL == 0 else f"{FAIL} tests FAILED, {PASS} passed.")
    sys.exit(1 if FAIL else 0)

"""Regression tests for mary_static_baseline_experiment.py."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tva.mary_static_baseline_experiment import (
    mary_symbol_energy_multiplier,
    bits_static_mary,
    optimize_mary,
)
from tva.switch_timing_information_rate_experiment import bits_static

PASS = 0
FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f"FAILED: {name}")


def test_binary_energy_multiplier_is_one():
    check("M=2 symbol-energy multiplier is 1.0 (reproduces the binary baseline)",
          math.isclose(mary_symbol_energy_multiplier(2), 1.0, rel_tol=1e-9))


def test_energy_multiplier_increases_with_m():
    mults = [mary_symbol_energy_multiplier(m) for m in (2, 4, 8, 16, 32)]
    check("required symbol energy strictly increases with M",
          all(mults[i] < mults[i + 1] for i in range(len(mults) - 1)))


def test_mary_at_m2_matches_v2_binary_baseline():
    for r in (1.0, 10.0, 100.0, 1000.0):
        check(f"bits_static_mary(M=2, r={r}) matches V2's bits_static",
              math.isclose(bits_static_mary(2, r, 2.0), bits_static(r, 2.0), rel_tol=1e-9))


def test_optimal_mary_never_worse_than_binary():
    for r in (1.0, 3.0, 10.0, 100.0, 1000.0):
        m_best, b_best = optimize_mary(r, 2.0)
        check(f"optimal M-ary bits/sec >= binary bits/sec at r={r}",
              b_best >= bits_static_mary(2, r, 2.0) - 1e-12)


def test_optimal_m_is_binary_in_strongly_power_limited_regime():
    # In this project's convention, larger r_mult = more power-starved.
    m_best, _ = optimize_mary(1000.0, 2.0)
    check("binary (M=2) is optimal once strongly power-limited", m_best == 2)


if __name__ == "__main__":
    test_binary_energy_multiplier_is_one()
    test_energy_multiplier_increases_with_m()
    test_mary_at_m2_matches_v2_binary_baseline()
    test_optimal_mary_never_worse_than_binary()
    test_optimal_m_is_binary_in_strongly_power_limited_regime()
    print(f"{PASS} tests passed." if FAIL == 0 else f"{FAIL} tests FAILED, {PASS} passed.")
    sys.exit(1 if FAIL else 0)

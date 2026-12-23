"""Regression tests for switch_timing_information_rate_experiment.py."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tva.switch_timing_information_rate_experiment import (
    b_const,
    eta,
    bits_static,
    bits_switched_radiated_matched,
    bits_switched_consumed_matched,
    optimize_gate,
    G_MULT_GRID,
)
from tva.gated_resonator import radiated_energy_fraction

PASS = 0
FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f"FAILED: {name}")


def test_b_const_known_value():
    check("b_const(2.0) matches hand calc", math.isclose(b_const(2.0), 1.0 / (math.pi * math.sqrt(2.0)), rel_tol=1e-9))


def test_eta_matches_gated_resonator_formula():
    for g in (0.01, 0.1, 1.0, 5.0):
        check(f"eta({g}) matches gated_resonator.radiated_energy_fraction",
              math.isclose(eta(g), radiated_energy_fraction(g, 1.0), rel_tol=1e-9))


def test_bits_static_is_power_or_bandwidth_limited_correctly():
    bconst = b_const(2.0)
    check("bandwidth-limited regime (small r_mult) hits b_const",
          math.isclose(bits_static(1.0, 2.0), bconst, rel_tol=1e-9))
    check("power-limited regime (large r_mult) hits 1/r_mult",
          math.isclose(bits_static(1000.0, 2.0), 1.0 / 1000.0, rel_tol=1e-9))


def test_radiated_matched_strictly_beats_consumed_matched_at_same_gate():
    # Ignoring efficiency cost (A) must never do worse than pricing it in (B)
    # at the same gate choice and r_mult, since (B)'s effective period is longer.
    for g in (0.5, 0.2, 0.05):
        a = bits_switched_radiated_matched(g, 10.0)
        b = bits_switched_consumed_matched(g, 10.0)
        check(f"condition A >= condition B at g={g}", a is not None and b is not None and a >= b)


def test_optimal_gate_for_consumed_matched_is_interior_not_boundary():
    g_best, b_best = optimize_gate(bits_switched_consumed_matched, 100.0, G_MULT_GRID)
    lo, hi = min(G_MULT_GRID), max(G_MULT_GRID)
    check("optimal g_mult is not at the grid's extreme ends", lo < g_best < hi)
    check("optimal bits_switched beats bits_static at r_mult=100",
          b_best > bits_static(100.0, 2.0))


if __name__ == "__main__":
    test_b_const_known_value()
    test_eta_matches_gated_resonator_formula()
    test_bits_static_is_power_or_bandwidth_limited_correctly()
    test_radiated_matched_strictly_beats_consumed_matched_at_same_gate()
    test_optimal_gate_for_consumed_matched_is_interior_not_boundary()
    print(f"{PASS} tests passed." if FAIL == 0 else f"{FAIL} tests FAILED, {PASS} passed.")
    sys.exit(1 if FAIL else 0)

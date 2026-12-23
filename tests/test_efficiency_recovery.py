"""Regression tests for efficiency_recovery_experiment.py."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tva.efficiency_recovery_experiment import (
    t_rep_mult_with_recovery,
    bits_switched_with_recovery,
    optimize_gate,
)
from tva.switch_timing_information_rate_experiment import bits_switched_consumed_matched, G_MULT_GRID

PASS = 0
FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f"FAILED: {name}")


def test_rho_zero_reproduces_v2_exactly():
    for g, r in ((0.5, 10.0), (0.1, 100.0), (1.0, 1.0)):
        a = t_rep_mult_with_recovery(g, r, rho=0.0)
        # V2's own formula: r_mult / eta(g)
        from tva.switch_timing_information_rate_experiment import eta
        b = r / eta(g)
        check(f"rho=0 T_rep matches V2 at g={g}, r={r}", math.isclose(a, b, rel_tol=1e-9))


def test_perfect_recovery_makes_consumption_gate_independent():
    # rho=1: T_rep_mult should reduce to r_mult (independent of gate/eta)
    for g in (0.01, 0.1, 0.5, 1.0, 2.0):
        t = t_rep_mult_with_recovery(g, r_mult=10.0, rho=1.0)
        check(f"rho=1 T_rep is gate-independent (g={g})", math.isclose(t, 10.0, rel_tol=1e-9))


def test_recovery_never_hurts():
    for r in (1.0, 10.0, 100.0, 1000.0):
        g_no_rec, b_no_rec = optimize_gate(bits_switched_consumed_matched, r, G_MULT_GRID)

        def f(g, r_mult):
            return bits_switched_with_recovery(g, r_mult, rho=0.5)

        g_rec, b_rec = optimize_gate(f, r, G_MULT_GRID)
        check(f"rho=0.5 bits/sec >= no-recovery bits/sec at r={r}", b_rec >= b_no_rec - 1e-9)


def test_higher_rho_never_worse_at_same_r_mult():
    for r in (1.0, 100.0):
        prev_best = -1.0
        for rho in (0.0, 0.3, 0.5, 0.7, 0.9, 0.99):
            def f(g, r_mult, _rho=rho):
                return bits_switched_with_recovery(g, r_mult, _rho)
            _, b = optimize_gate(f, r, G_MULT_GRID)
            check(f"bits/sec non-decreasing in rho at r={r}, rho={rho}", b >= prev_best - 1e-9)
            prev_best = b


if __name__ == "__main__":
    test_rho_zero_reproduces_v2_exactly()
    test_perfect_recovery_makes_consumption_gate_independent()
    test_recovery_never_hurts()
    test_higher_rho_never_worse_at_same_r_mult()
    print(f"{PASS} tests passed." if FAIL == 0 else f"{FAIL} tests FAILED, {PASS} passed.")
    sys.exit(1 if FAIL else 0)

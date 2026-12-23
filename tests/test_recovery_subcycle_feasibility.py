"""Regression tests for recovery_subcycle_feasibility_experiment.py."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tva.recovery_subcycle_feasibility_experiment import cycles_at_gate
from tva.chu_limit import chu_q

PASS = 0
FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f"FAILED: {name}")


def test_cycles_matches_hand_calc():
    ka = 0.5
    q = chu_q(ka)
    g = 0.1
    expected = g * q / math.pi
    check("cycles_at_gate matches g_mult*Q/pi", math.isclose(cycles_at_gate(g, ka), expected, rel_tol=1e-9))


def test_cycles_decreases_with_larger_ka_at_fixed_gate():
    g = 0.1
    cycles = [cycles_at_gate(g, ka) for ka in (0.05, 0.1, 0.2, 0.3, 0.5)]
    check("cycle count strictly decreases as ka grows (lower Q)",
          all(cycles[i] > cycles[i + 1] for i in range(len(cycles) - 1)))


def test_cycles_scales_linearly_with_gate():
    ka = 0.2
    c1 = cycles_at_gate(0.1, ka)
    c2 = cycles_at_gate(0.2, ka)
    check("cycle count scales linearly with gate multiple", math.isclose(c2, 2 * c1, rel_tol=1e-9))


if __name__ == "__main__":
    test_cycles_matches_hand_calc()
    test_cycles_decreases_with_larger_ka_at_fixed_gate()
    test_cycles_scales_linearly_with_gate()
    print(f"{PASS} tests passed." if FAIL == 0 else f"{FAIL} tests FAILED, {PASS} passed.")
    sys.exit(1 if FAIL else 0)

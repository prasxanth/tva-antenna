"""Regression tests for realistic_recovery_circuit_experiment.py."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tva.realistic_recovery_circuit_experiment import rho_eff, bits_switched_realistic_recovery
from tva.efficiency_recovery_experiment import bits_switched_with_recovery
from tva.switch_timing_information_rate_experiment import bits_switched_consumed_matched

PASS = 0
FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f"FAILED: {name}")


def test_zero_loss_reproduces_v5_exactly():
    for g, rho in ((0.1, 0.9), (0.5, 0.5), (1.0, 0.3)):
        check(f"loss_frac=0 reproduces rho_nominal exactly at g={g}", math.isclose(rho_eff(g, rho, 0.0), rho, rel_tol=1e-9))


def test_short_gate_preserves_more_efficiency_than_long_gate():
    rho_nom, loss = 0.9, 0.1
    r_short = rho_eff(0.01, rho_nom, loss)
    r_long = rho_eff(5.0, rho_nom, loss)
    check("a short gate retains more effective recovery efficiency than a long one",
          r_short > r_long)


def test_effective_efficiency_never_negative():
    for g in (0.001, 0.01, 0.1, 1.0, 10.0):
        check(f"rho_eff is never negative at g={g}", rho_eff(g, 0.9, 0.5) >= 0.0)


def test_realistic_recovery_never_worse_than_no_recovery():
    # With a large enough loss, realistic recovery should fall back to
    # no-recovery behavior, never dip below it.
    from tva.switch_timing_information_rate_experiment import optimize_gate, G_MULT_GRID

    for r in (1.0, 100.0):
        g_no_rec, b_no_rec = optimize_gate(bits_switched_consumed_matched, r, G_MULT_GRID)

        def f(g, r_mult):
            return bits_switched_realistic_recovery(g, r_mult, rho_nominal=0.9, loss_frac=0.5)

        g_best, b_best = optimize_gate(f, r, G_MULT_GRID)
        check(f"realistic recovery (high loss) never worse than no recovery at r={r}",
              b_best >= b_no_rec - 1e-9)


if __name__ == "__main__":
    test_zero_loss_reproduces_v5_exactly()
    test_short_gate_preserves_more_efficiency_than_long_gate()
    test_effective_efficiency_never_negative()
    test_realistic_recovery_never_worse_than_no_recovery()
    print(f"{PASS} tests passed." if FAIL == 0 else f"{FAIL} tests FAILED, {PASS} passed.")
    sys.exit(1 if FAIL else 0)

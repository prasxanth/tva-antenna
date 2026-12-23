"""Regression test for ka_independence_check_experiment.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tva.ka_independence_check_experiment import b_chu_tau_product, KA_VALUES

PASS = 0
FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f"FAILED: {name}")


def test_b_chu_tau_product_is_constant_across_ka():
    values = [b_chu_tau_product(ka) for ka in KA_VALUES]
    spread = (max(values) - min(values)) / (sum(values) / len(values))
    check("B_chu*tau_amp is constant to near machine precision across a 200x ka range",
          spread < 1e-10)


if __name__ == "__main__":
    test_b_chu_tau_product_is_constant_across_ka()
    print(f"{PASS} tests passed." if FAIL == 0 else f"{FAIL} tests FAILED, {PASS} passed.")
    sys.exit(1 if FAIL else 0)

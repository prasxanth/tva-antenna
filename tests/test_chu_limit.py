"""Regression tests for chu_limit.py -- sanity checks against known values."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tva.chu_limit import chu_q, max_fractional_bandwidth, max_bandwidth_hz

PASS = 0
FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f"FAILED: {name}")


def test_chu_q_known_value():
    # ka = 0.5 -> Q = 1/0.5 + 1/0.125 = 2 + 8 = 10
    check("chu_q(0.5) == 10", math.isclose(chu_q(0.5), 10.0, rel_tol=1e-9))


def test_chu_q_monotonic_decreasing_in_ka():
    qs = [chu_q(ka) for ka in (0.05, 0.1, 0.2, 0.5, 1.0)]
    check("chu_q monotonically decreases as ka grows", all(qs[i] > qs[i + 1] for i in range(len(qs) - 1)))


def test_fbw_known_value():
    # ka=0.5 -> Q=10, vswr=2 -> FBW = (2-1)/(10*sqrt(2)) = 0.0707...
    fbw = max_fractional_bandwidth(0.5, vswr=2.0)
    check("FBW(ka=0.5, vswr=2) matches hand calc", math.isclose(fbw, 1.0 / (10.0 * math.sqrt(2.0)), rel_tol=1e-9))


def test_fbw_increases_with_vswr_tolerance():
    fbw_tight = max_fractional_bandwidth(0.3, vswr=1.5)
    fbw_loose = max_fractional_bandwidth(0.3, vswr=3.0)
    check("looser VSWR tolerance allows more bandwidth", fbw_loose > fbw_tight)


def test_max_bandwidth_hz_scales_with_f0():
    bw1 = max_bandwidth_hz(1e9, 0.1)
    bw2 = max_bandwidth_hz(2e9, 0.1)
    check("bandwidth_hz scales linearly with f0", math.isclose(bw2, 2 * bw1, rel_tol=1e-9))


if __name__ == "__main__":
    test_chu_q_known_value()
    test_chu_q_monotonic_decreasing_in_ka()
    test_fbw_known_value()
    test_fbw_increases_with_vswr_tolerance()
    test_max_bandwidth_hz_scales_with_f0()
    print(f"{PASS} tests passed." if FAIL == 0 else f"{FAIL} tests FAILED, {PASS} passed.")
    sys.exit(1 if FAIL else 0)

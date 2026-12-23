"""Backlog item 9: V2's docstring asserts, via algebra on paper, that
B_chu(ka)*tau_amp(ka) is a ka-independent universal constant, and
that this is why the PPM-vs-static bits/sec comparison in V2/V3/V5
needed no sweep over ka. That algebra was never checked against the
actual code (chu_limit.py and gated_resonator.py were written and
tested separately). This script closes that gap: compute
B_chu(ka)*tau_amp(ka) directly from the real functions, across a
much wider range of ka than V1-V6 ever used, and confirm it is
constant to numerical precision -- catching any implementation drift
between the two modules that paper algebra alone could not.
"""
from __future__ import annotations

from tva.chu_limit import chu_q, max_fractional_bandwidth
from tva.gated_resonator import amplitude_time_constant

F0_HZ = 1.0e8
KA_VALUES = [0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0, 2.0]
VSWR = 2.0


def b_chu_tau_product(ka: float, f0_hz: float = F0_HZ, vswr: float = VSWR) -> float:
    q = chu_q(ka)
    fbw = max_fractional_bandwidth(ka, vswr=vswr)
    tau_amp = amplitude_time_constant(f0_hz, q)
    b_chu_hz = fbw * f0_hz
    return b_chu_hz * tau_amp


def main():
    print("=== Backlog item 9: is B_chu*tau_amp really ka-independent in the actual code? ===\n")
    print(f"{'ka':>8} {'Q_chu':>12} {'FBW_chu':>12} {'tau_amp_ns':>12} {'B_chu*tau_amp':>16}")
    values = []
    for ka in KA_VALUES:
        q = chu_q(ka)
        fbw = max_fractional_bandwidth(ka, vswr=VSWR)
        tau_amp = amplitude_time_constant(F0_HZ, q)
        product = b_chu_tau_product(ka)
        values.append(product)
        print(f"{ka:>8.3f} {q:>12.4f} {fbw:>12.6f} {tau_amp*1e9:>12.4f} {product:>16.8f}")
    spread = (max(values) - min(values)) / (sum(values) / len(values))
    print(f"\nrelative spread across {len(KA_VALUES)} ka values spanning "
          f"{KA_VALUES[0]} to {KA_VALUES[-1]} (a {KA_VALUES[-1]/KA_VALUES[0]:.0f}x range): "
          f"{spread:.2e}")
    print("(should be ~0, i.e. machine-precision-level, confirming the universal constant)")


if __name__ == "__main__":
    main()

"""Backlog item 5: V2 used a deliberately weak (1 bit/symbol, binary)
static CW baseline. Does PPM-via-gating's 3-12x bits/sec advantage
survive against a fairer M-ary (M-PSK) static baseline, which packs
more bits per symbol at the cost of needing more energy per symbol
for the same reliability?

Standard M-PSK scaling (textbook, not a claim of this project): for a
fixed symbol-error-rate target, the minimum Euclidean distance
between adjacent constellation points scales as sqrt(Es)*sin(pi/M),
so the symbol energy needed to hold a fixed error rate as M grows
scales as

    Es(M) = Es(2) / sin(pi/M)**2

(normalized so Es(2) reproduces the binary baseline used throughout
this project as E_min). Combined with log2(M) bits/symbol and the
same Nyquist symbol-rate-at-the-Chu-bandwidth reasoning used in
switch_timing_information_rate_experiment.py, this gives a
dimensionless M-ary static bits/sec model directly comparable to
that module's PPM-via-gating result.
"""
from __future__ import annotations

import math

from tva.switch_timing_information_rate_experiment import (
    b_const,
    bits_switched_consumed_matched,
    optimize_gate,
    R_MULTS,
    G_MULT_GRID,
)


def mary_symbol_energy_multiplier(m: int) -> float:
    """Es(M)/Es(2): how much more symbol energy M-PSK needs vs. binary,
    for the same symbol-error-rate target (minimum-distance scaling)."""
    if m < 2:
        raise ValueError("m must be >= 2")
    return 1.0 / math.sin(math.pi / m) ** 2


def bits_static_mary(m: int, r_mult: float, vswr: float = 2.0) -> float:
    """Bits/sec (units of 1/tau_amp) for M-PSK CW modulation at the Chu
    bound, given power-budget parameter r_mult = E_min/(P_avg*tau_amp),
    E_min being the SAME binary detectability threshold used throughout."""
    r_eff = r_mult * mary_symbol_energy_multiplier(m)
    symbol_rate = min(b_const(vswr), 1.0 / r_eff)
    return math.log2(m) * symbol_rate


M_GRID = [2 ** k for k in range(1, 17)]  # 2, 4, 8, ..., 65536


def optimize_mary(r_mult: float, vswr: float = 2.0) -> tuple[int, float]:
    best_m, best_bits = None, -1.0
    for m in M_GRID:
        b = bits_static_mary(m, r_mult, vswr)
        if b > best_bits:
            best_m, best_bits = m, b
    return best_m, best_bits


def main():
    vswr = 2.0
    print(f"=== Backlog item 5: PPM-via-gating vs. a fair M-ary static CW baseline (vswr={vswr}) ===\n")
    print(f"{'r_mult':>10} {'best_M':>8} {'bits_Mary':>12} {'best_g_mult':>14} "
          f"{'bits_PPM':>12} {'PPM/Mary':>10} {'PPM/binary':>12}")
    for r in R_MULTS:
        m_best, b_mary = optimize_mary(r, vswr)
        g_best, b_ppm = optimize_gate(bits_switched_consumed_matched, r, G_MULT_GRID)
        b_binary = bits_static_mary(2, r, vswr)  # == V2's bits_static(r, vswr)
        ratio_vs_mary = b_ppm / b_mary if b_mary > 0 else float("nan")
        ratio_vs_binary = b_ppm / b_binary if b_binary > 0 else float("nan")
        print(f"{r:>10.1f} {m_best:>8d} {b_mary:>12.6f} {g_best:>14.4f} "
              f"{b_ppm:>12.6f} {ratio_vs_mary:>10.2f} {ratio_vs_binary:>12.2f}")


if __name__ == "__main__":
    main()

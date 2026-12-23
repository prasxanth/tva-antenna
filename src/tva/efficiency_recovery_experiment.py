"""Backlog item 4 (last open item from the original backlog): V1/V2
assumed undischarged energy from an early-gated shot is simply lost.
Baum's notes mention energy-recovery/recharge circuits. If a
recovery circuit captures a fraction `rho` of each shot's
undischarged energy and returns it to the storage reservoir for the
NEXT shot, does that change V2's optimal gate duration and
achievable bits/sec?

Model: per shot, stored energy E_store is set so that the radiated
energy eta(gate)*E_store hits the fixed detectability target E_min
(same convention as V2): E_store = E_min/eta(gate). Without
recovery, the full E_store must be freshly supplied every shot. With
recovery efficiency rho, a fraction rho of the undischarged energy
(1-eta(gate))*E_store is returned and offsets the NEXT shot's fresh
energy need, so in steady state the fresh (consumed) energy per shot
is

    E_fresh = E_store * (1 - rho*(1 - eta(gate)))

which reduces exactly to V2's E_store (rho=0, no recovery) and to
E_min (rho=1, perfect recovery -- consumption becomes independent of
gate duration entirely, since nothing is ever truly wasted). Real
recovery circuits have their own losses, so rho=1 is an idealization;
rho is swept across a realistic range instead of assumed.

This changes V2's T_rep_mult formula:
    T_rep_mult(g, rho) = r_mult * (1 - rho*(1-eta(g))) / eta(g)
(rho=0 reproduces V2's T_rep_mult = r_mult/eta(g) exactly).

No recovery analogue exists for the static CW baseline (there is no
per-shot "undischarged energy" in continuous operation), so only the
switched system's numbers change; the static baseline from V2/V3 is
unaffected and reused as-is.
"""
from __future__ import annotations

import math

from tva.switch_timing_information_rate_experiment import (
    eta,
    bits_static,
    optimize_gate,
    R_MULTS,
    G_MULT_GRID,
)


def t_rep_mult_with_recovery(g_mult: float, r_mult: float, rho: float) -> float:
    e = eta(g_mult)
    if e <= 0:
        return float("inf")
    return r_mult * (1.0 - rho * (1.0 - e)) / e


def bits_switched_with_recovery(g_mult: float, r_mult: float, rho: float):
    t_rep_mult = t_rep_mult_with_recovery(g_mult, r_mult, rho)
    if g_mult >= t_rep_mult:
        return None
    n_slots = t_rep_mult / g_mult
    return math.log2(n_slots) / t_rep_mult


RHOS = [0.0, 0.3, 0.5, 0.7, 0.9, 0.99]


def main():
    vswr = 2.0
    print("=== Backlog item 4: does energy recovery change V2's optimal gate / bits/sec? ===\n")
    for r in R_MULTS:
        bstat = bits_static(r, vswr)
        print(f"--- r_mult={r} (bits_static={bstat:.6f}) ---")
        print(f"{'rho':>6} {'best_g_mult':>14} {'bits_switched':>14} {'ratio_to_static':>16} "
              f"{'ratio_to_rho0':>14} {'eta_at_best':>12}")
        b_rho0 = None
        for rho in RHOS:
            def f(g, r_mult, _rho=rho):
                return bits_switched_with_recovery(g, r_mult, _rho)
            g_best, b_best = optimize_gate(f, r, G_MULT_GRID)
            if b_rho0 is None:
                b_rho0 = b_best
            e_best = eta(g_best) if g_best is not None else float("nan")
            ratio_static = b_best / bstat if bstat > 0 else float("nan")
            ratio_rho0 = b_best / b_rho0 if b_rho0 else float("nan")
            print(f"{rho:>6.2f} {g_best:>14.4f} {b_best:>14.6f} {ratio_static:>16.2f} "
                  f"{ratio_rho0:>14.2f} {e_best:>12.4f}")
        print()


if __name__ == "__main__":
    main()

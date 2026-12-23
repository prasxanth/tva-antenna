"""Backlog item 7: V5 treated recovery efficiency rho as a free,
GATE-INDEPENDENT parameter. A real recovery circuit more plausibly
has its own fixed overhead loss per operation (switching losses,
rectifier drop, etc.) rather than a pure fractional efficiency, so
its EFFECTIVE efficiency should depend on how much undischarged
energy there actually is to recover each shot -- which itself
depends on gate duration (eta(gate)).

Model: a recovery circuit with nominal efficiency rho_nominal and a
fixed loss `loss_frac` (as a fraction of the per-shot stored energy
E_store, gate-independent -- a fixed circuit overhead). Applied to
an undischarged quantity (1-eta(gate))*E_store, the effective
recovery efficiency is

    rho_eff(gate) = max(0, rho_nominal - loss_frac / (1 - eta(gate)))

This reduces exactly to V5's gate-independent rho when loss_frac=0.
As the gate shortens (eta -> 0, more energy left undischarged), the
fixed loss matters proportionally LESS, so rho_eff -> rho_nominal.
As the gate lengthens (eta -> 1, almost nothing left to recover),
the same fixed loss matters proportionally MORE and can swamp the
tiny amount available, driving rho_eff to 0 -- recovery becomes
pointless exactly where there is little left to recover anyway,
which is also exactly where V5 found recovery barely mattered.
"""
from __future__ import annotations

import math

from tva.switch_timing_information_rate_experiment import eta, bits_static, optimize_gate, G_MULT_GRID
from tva.efficiency_recovery_experiment import bits_switched_with_recovery


def rho_eff(g_mult: float, rho_nominal: float, loss_frac: float) -> float:
    e = eta(g_mult)
    undischarged = 1.0 - e
    if undischarged <= 0:
        return 0.0
    return max(0.0, rho_nominal - loss_frac / undischarged)


def bits_switched_realistic_recovery(g_mult: float, r_mult: float, rho_nominal: float, loss_frac: float):
    return bits_switched_with_recovery(g_mult, r_mult, rho_eff(g_mult, rho_nominal, loss_frac))


LOSS_FRACS = [0.0, 0.01, 0.05, 0.1, 0.2]
RHO_NOMINAL = 0.9
R_MULTS = [1.0, 10.0, 100.0, 1000.0]


def main():
    print(f"=== Backlog item 7: a more realistic (gate-coupled) recovery circuit, rho_nominal={RHO_NOMINAL} ===\n")
    for r in R_MULTS:
        bstat = bits_static(r, 2.0)
        print(f"--- r_mult={r} (bits_static={bstat:.6f}) ---")
        print(f"{'loss_frac':>10} {'best_g_mult':>14} {'bits_switched':>14} {'rho_eff_at_best':>16} "
              f"{'ratio_to_ideal_recovery':>24}")
        b_ideal = None
        for loss_frac in LOSS_FRACS:
            def f(g, r_mult, _lf=loss_frac):
                return bits_switched_realistic_recovery(g, r_mult, RHO_NOMINAL, _lf)
            g_best, b_best = optimize_gate(f, r, G_MULT_GRID)
            if b_ideal is None:
                b_ideal = b_best  # loss_frac=0.0, listed first
            r_eff = rho_eff(g_best, RHO_NOMINAL, loss_frac)
            print(f"{loss_frac:>10.2f} {g_best:>14.4f} {b_best:>14.6f} {r_eff:>16.4f} "
                  f"{b_best/b_ideal:>24.3f}")
        print()


if __name__ == "__main__":
    main()

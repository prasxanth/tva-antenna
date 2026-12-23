"""H2 (backlog item 2): does repeatedly gating the same Chu-bound
resonator at different times, to encode information in BURST
POSITION (classic pulse-position keying, PPM), deliver more bits/sec
than a continuously-modulated static antenna of the SAME electrical
size and SAME average power budget?

This builds directly on V1's gated-resonator model. Two fairness
conditions are compared, because they give different (and both
honest) answers:

(A) RADIATED-power-matched: both systems spend the same average
    RADIATED power. This ignores that gating wastes stored energy
    (V1's efficiency curve) -- it only accounts for what reaches the
    far field. Under this condition, as shown below, "gate as
    aggressively as possible" always wins, without bound -- a
    misleadingly optimistic conclusion that hides the real cost.

(B) CONSUMED-power-matched (the honest comparison): both systems
    spend the same average power to CHARGE/DRIVE the structure,
    i.e. the switched system must account for V1's radiated-energy
    inefficiency (most of the stored energy is wasted at short gate
    durations). This gives a finite, non-trivial optimum gate
    duration, and a real answer to whether PPM-via-gating beats
    static modulation once its own inefficiency is priced in.

Key simplifying assumptions (explicitly bounding this claim's scope):
  - A single fixed "detectability threshold" energy E_min is assumed
    sufficient for reliable reception of either one static symbol or
    one burst-position marker -- no actual noise/SNR model.
  - Static baseline uses binary (1 bit/symbol) modulation at the
    Nyquist rate set by the Chu bandwidth -- a conservative baseline;
    M-ary static modulation would narrow any gap found here (deferred
    to a follow-up item).
  - Slot width for PPM is taken equal to the gate duration itself
    (no guard time / switch recovery overhead beyond the gate).

Analytical shortcut used here: for a Chu-bound resonator,
FBW_chu(ka) * Q_chu(ka) = (vswr - 1) / sqrt(vswr), a ka-INDEPENDENT
constant (Q cancels out of the Chu FBW formula). Combined with
tau_amp = Q / (pi * f0), this makes B_chu * tau_amp = (vswr-1) /
(pi*sqrt(vswr)) -- also ka-independent. So the entire comparison
below is dimensionless and universal across every ka; no need to
sweep it (this itself is a byproduct finding, consistent with V1's
observation that the gating tradeoff curve was ka-independent once
normalized by tau_amp).
"""
from __future__ import annotations

import math


def b_const(vswr: float = 2.0) -> float:
    """Chu bandwidth-decay-time product B_chu*tau_amp, a ka-independent constant."""
    return (vswr - 1.0) / (math.pi * math.sqrt(vswr))


def eta(g_mult: float) -> float:
    """Radiated-energy fraction for gate = g_mult*tau_amp (V1's closed form)."""
    return 1.0 - math.exp(-2.0 * g_mult)


def bits_static(r_mult: float, vswr: float = 2.0) -> float:
    """Bits/sec (units of 1/tau_amp) for 1-bit/symbol CW modulation at the Chu
    bound, given power-budget parameter r_mult = E_min/(P_avg*tau_amp)."""
    return min(b_const(vswr), 1.0 / r_mult)


def bits_switched_radiated_matched(g_mult: float, r_mult: float) -> float | None:
    """Condition (A): radiated power matched. T_rep = r_mult*tau_amp (fixed,
    independent of gate -- ignores the inefficiency cost of gating)."""
    t_rep_mult = r_mult
    if g_mult >= t_rep_mult:
        return None
    n_slots = t_rep_mult / g_mult
    return math.log2(n_slots) / t_rep_mult


def bits_switched_consumed_matched(g_mult: float, r_mult: float) -> float | None:
    """Condition (B): consumed (stored/charged) power matched -- the honest
    comparison. T_rep grows as gate shrinks, because eta(g_mult) shrinks and
    more total energy must be spent per unit radiated energy."""
    e = eta(g_mult)
    if e <= 0:
        return None
    t_rep_mult = r_mult / e
    if g_mult >= t_rep_mult:
        return None
    n_slots = t_rep_mult / g_mult
    return math.log2(n_slots) / t_rep_mult


def optimize_gate(bits_fn, r_mult: float, g_mults) -> tuple[float, float]:
    """Grid search over candidate g_mults for the one maximizing bits_fn."""
    best_g, best_bits = None, -1.0
    for g in g_mults:
        b = bits_fn(g, r_mult)
        if b is not None and b > best_bits:
            best_g, best_bits = g, b
    return best_g, best_bits


R_MULTS = [1.0, 3.0, 10.0, 30.0, 100.0, 300.0, 1000.0, 3000.0, 10000.0]
G_MULT_GRID = [10 ** ((100 - x) / 20.0) for x in range(0, 300)]  # dense log grid, 1e5 down to 1e-10


def main():
    vswr = 2.0
    bconst = b_const(vswr)
    print(f"=== H2: switch-timing (PPM) information rate vs static CW, Chu bound (vswr={vswr}) ===")
    print(f"Universal constant B_chu*tau_amp = {bconst:.5f} (same for every ka)\n")

    print("--- Condition (A): RADIATED-power-matched (ignores gating's own inefficiency) ---")
    print(f"{'r_mult':>10} {'bits_static':>12} {'best_g_mult':>14} {'bits_switched':>14} {'ratio':>10}")
    for r in R_MULTS:
        bstat = bits_static(r, vswr)
        g_best, b_best = optimize_gate(bits_switched_radiated_matched, r, G_MULT_GRID)
        ratio = (b_best / bstat) if (b_best is not None and bstat > 0) else float("nan")
        print(f"{r:>10.1f} {bstat:>12.6f} {g_best:>14.2e} {b_best:>14.6f} {ratio:>10.2f}")
    print("  -> under this condition, bits_switched keeps growing as g_mult shrinks")
    print("     (the grid's smallest g_mult always wins) -- an artifact of ignoring")
    print("     V1's radiated-energy efficiency cost. See condition (B) below.\n")

    print("--- Condition (B): CONSUMED-power-matched (honest; prices in V1's efficiency) ---")
    print(f"{'r_mult':>10} {'bits_static':>12} {'best_g_mult':>14} {'bits_switched':>14} "
          f"{'ratio':>10} {'eta_at_best':>12} {'n_slots_at_best':>16}")
    for r in R_MULTS:
        bstat = bits_static(r, vswr)
        g_best, b_best = optimize_gate(bits_switched_consumed_matched, r, G_MULT_GRID)
        ratio = (b_best / bstat) if (b_best is not None and bstat > 0) else float("nan")
        e_best = eta(g_best) if g_best is not None else float("nan")
        n_slots = (r / e_best) / g_best if g_best else float("nan")
        print(f"{r:>10.1f} {bstat:>12.6f} {g_best:>14.4f} {b_best:>14.6f} "
              f"{ratio:>10.2f} {e_best:>12.4f} {n_slots:>16.2f}")


if __name__ == "__main__":
    main()

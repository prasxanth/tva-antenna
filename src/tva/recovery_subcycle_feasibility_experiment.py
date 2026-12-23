"""Backlog item 6: V5 found the optimal gate duration shrinks a lot
as recovery efficiency rho improves. V1 flagged gate durations below
roughly one RF cycle (gate*f0 < 1) as a different, harder physical
regime (sub-cycle switching) for lower-Q (larger ka) structures.
Does V5's recovery-boosted optimum actually fall into that regime
for some electrical sizes -- bounding how much of V5's benefit is
actually realizable, as opposed to a purely formal/dimensionless
result?

RF cycles within a gate = (g_mult * tau_amp) * f0 = g_mult * Q / pi
(since tau_amp = Q/(pi*f0)), which depends on ka through Q_chu(ka)
alone -- this is why the check has to be redone per ka; V2/V3/V5's
bits/sec comparison was ka-independent, but THIS feasibility
question is not (it's about absolute cycle count, which depends on
Q).
"""
from __future__ import annotations

import math

from tva.chu_limit import chu_q
from tva.efficiency_recovery_experiment import bits_switched_with_recovery
from tva.switch_timing_information_rate_experiment import optimize_gate, G_MULT_GRID

KA_VALUES = [0.05, 0.1, 0.2, 0.3, 0.5]  # same set used throughout V1
R_MULTS_TO_CHECK = [1.0, 100.0, 10000.0]
RHOS_TO_CHECK = [0.0, 0.5, 0.9, 0.99]


def cycles_at_gate(g_mult: float, ka: float) -> float:
    q = chu_q(ka)
    return g_mult * q / math.pi


def main():
    print("=== Backlog item 6: is V5's recovery-boosted optimal gate physically realizable? ===")
    print("(cycles < 1.0 means the optimal gate falls in V1's flagged sub-cycle regime)\n")
    for r in R_MULTS_TO_CHECK:
        print(f"--- r_mult={r} ---")
        print(f"{'rho':>6} {'g_mult*':>10} " + " ".join(f"ka={ka:>5}" for ka in KA_VALUES))
        for rho in RHOS_TO_CHECK:
            def f(g, r_mult, _rho=rho):
                return bits_switched_with_recovery(g, r_mult, _rho)
            g_best, _ = optimize_gate(f, r, G_MULT_GRID)
            cycles = [cycles_at_gate(g_best, ka) for ka in KA_VALUES]
            flags = " ".join(f"{c:>8.3f}{'*' if c < 1.0 else ' '}" for c in cycles)
            print(f"{rho:>6.2f} {g_best:>10.4f} {flags}")
        print()
    print("(*) marks a (rho, r_mult, ka) combination where the recovery-optimal gate is")
    print("sub-cycle for that ka -- a harder, numerically-flagged regime per V1, not a")
    print("reliable claim of realizable benefit there.")


if __name__ == "__main__":
    main()

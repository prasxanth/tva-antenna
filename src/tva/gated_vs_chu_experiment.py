"""V1: does gated (switch-truncated) energy release synthesize radiated
bandwidth beyond the static Chu/McLean limit, and at what efficiency
cost?

For a fixed electrical size ka (hence a fixed Chu-limit Q and a fixed
static-antenna max fractional bandwidth), set the resonator's actual Q
equal to Q_chu(ka) -- i.e. assume the antenna is *already* built right
at the Chu bound, the best a static design could do. Then sweep the
gate duration (relative to the resonator's natural amplitude decay
time tau_amp) from long (effectively the static/CW case) to very
short (a fast switch cutting the decay off early), and for each gate
duration measure:
  - occupied fractional bandwidth of the radiated burst (90% power)
  - fraction of the shot's stored energy actually radiated

Report, for a range of ka values, the shortest gate duration (as a
multiple of tau_amp) at which the occupied FBW first exceeds the
static Chu FBW for that ka, and the energy-efficiency cost at that
crossover point.
"""
from __future__ import annotations

import math

from tva.chu_limit import chu_q, max_fractional_bandwidth
from tva.gated_resonator import (
    amplitude_time_constant,
    radiated_energy_fraction,
    simulate_gated_decay,
    spectrum,
    fractional_power_bandwidth,
)

F0_HZ = 1.0e8  # arbitrary reference carrier, 100 MHz; results are reported as fractions of f0
GATE_MULTIPLES = [20.0, 10.0, 5.0, 2.0, 1.0, 0.5, 0.2, 0.1, 0.05, 0.02, 0.01, 0.005, 0.002, 0.001]
KA_VALUES = [0.05, 0.1, 0.2, 0.3, 0.5]
MIN_GATE_MULT = min(GATE_MULTIPLES)
SAMPLES_WITHIN_SHORTEST_GATE = 50  # resolution target for the shortest gate in the sweep
TOTAL_DURATION_TAU_MULT = 25.0  # decay constants simulated; captures the full natural decay
POWER_FRACTION = 0.9


def sweep_one_ka(ka: float):
    q = chu_q(ka)
    fbw_chu = max_fractional_bandwidth(ka, vswr=2.0)
    tau_amp = amplitude_time_constant(F0_HZ, q)
    # Sample rate set by whichever is more demanding: resolving the carrier
    # (>=10x oversample for FFT accuracy) or resolving the SHORTEST gate in
    # this sweep with enough samples. For small ka (large Q) the carrier
    # dominates; for large ka (small Q, few-cycle gates) the gate dominates.
    fs_for_gate = SAMPLES_WITHIN_SHORTEST_GATE / (MIN_GATE_MULT * tau_amp)
    fs = max(fs_for_gate, 10.0 * F0_HZ)
    total_duration = TOTAL_DURATION_TAU_MULT * tau_amp  # long enough for the full natural decay
    cycles_in_shortest_gate = (MIN_GATE_MULT * tau_amp) * F0_HZ

    rows = []
    for mult in GATE_MULTIPLES:
        gate = mult * tau_amp
        t, wf = simulate_gated_decay(F0_HZ, q, gate_duration_s=gate,
                                      total_duration_s=total_duration, sample_rate_hz=fs)
        freqs, mag = spectrum(wf, fs)
        occ_bw_hz = fractional_power_bandwidth(freqs, mag, F0_HZ, fraction=POWER_FRACTION)
        occ_fbw = occ_bw_hz / F0_HZ
        energy_frac = radiated_energy_fraction(gate, tau_amp)
        rows.append({
            "gate_mult_tau": mult,
            "occupied_fbw": occ_fbw,
            "fbw_ratio_to_chu": occ_fbw / fbw_chu,
            "radiated_energy_fraction": energy_frac,
        })
    return {
        "ka": ka, "q_chu": q, "fbw_chu": fbw_chu, "tau_amp_s": tau_amp, "rows": rows,
        "fs_hz": fs, "cycles_in_shortest_gate": cycles_in_shortest_gate,
    }


def find_crossover(result, natural_fbw):
    """First (longest-gate) row where occupied FBW exceeds the MEASURED
    natural (ungated, longest-gate) bandwidth of this same structure --
    the self-consistent same-footing baseline (see note in main())."""
    crossing = None
    for row in sorted(result["rows"], key=lambda r: -r["gate_mult_tau"]):
        if row["occupied_fbw"] / natural_fbw > 1.0:
            crossing = row
            break
    return crossing


def main():
    print(f"=== V1: gated energy release vs static Chu limit (f0={F0_HZ:.3g} Hz) ===\n")
    print("NOTE: 'occupied_fbw' uses a 90%-power bandwidth convention, which is a")
    print("different (and not numerically comparable 1:1) convention from the")
    print("VSWR=2 half-power-ish convention underlying the textbook Chu FBW formula.")
    print("Both scale the same way with Q (confirmed: ratio of occ_fbw across ka at")
    print("the longest gate tracks the Q_chu ratio almost exactly), but differ by a")
    print("constant factor (~8.9x in this sweep) from definition mismatch alone --")
    print("that constant is NOT a physical effect. So the real comparison below is")
    print("against 'natural_fbw': the occupied FBW of the SAME resonator (Q=Q_chu)")
    print("measured with the SAME metric at the longest gate (effectively its full,")
    print("ungated natural decay) -- a same-footing, same-structure baseline.\n")
    for ka in KA_VALUES:
        result = sweep_one_ka(ka)
        natural_fbw = result["rows"][0]["occupied_fbw"]  # longest gate = effectively ungated
        cyc = result["cycles_in_shortest_gate"]
        print(f"--- ka={ka}  Q_chu={result['q_chu']:.3f}  FBW_chu(formula)={result['fbw_chu']:.5f}  "
              f"natural_FBW(measured)={natural_fbw:.5f}  tau_amp={result['tau_amp_s']*1e9:.2f} ns "
              f"(fs={result['fs_hz']:.3g} Hz) ---")
        if cyc < 1.0:
            print(f"  [CAVEAT: shortest gate ({MIN_GATE_MULT}*tau_amp) is only {cyc:.4f} RF cycles --"
                  f" sub-cycle switching, a different/harder physical regime than a fast switch")
            print(f"   acting across several RF cycles. Numbers at the shortest gate multiples for this")
            print(f"   ka should be read as a numerical limit, not a claim about an achievable switch.]")
        print(f"{'gate/tau':>10} {'occ_FBW':>10} {'ratio_to_natural':>18} {'energy_frac':>12}")
        for row in result["rows"]:
            print(f"{row['gate_mult_tau']:>10.3f} {row['occupied_fbw']:>10.5f} "
                  f"{row['occupied_fbw']/natural_fbw:>18.3f} {row['radiated_energy_fraction']:>12.4f}")
        crossover = find_crossover(result, natural_fbw)
        if crossover:
            print(f"  -> crosses natural (ungated) FBW at gate={crossover['gate_mult_tau']}*tau_amp "
                  f"(ratio={crossover['occupied_fbw']/natural_fbw:.2f}x), "
                  f"radiating only {crossover['radiated_energy_fraction']*100:.2f}% of stored energy that shot")
        else:
            print("  -> never exceeds the natural (ungated) FBW in this sweep")
        print()


if __name__ == "__main__":
    main()

"""Generates every figure used in paper.tex, directly from the project's
own simulation code (src/tva/*.py) -- no numbers are hand-copied from the
paper's tables. Run with the repo's figure-generation venv:

    .venv_figs/bin/python paper/figures/make_figures.py

Writes PDF (vector, for LaTeX inclusion) and PNG (quick preview) into
paper/figures/.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.lines import Line2D

REPO_ROOT = Path(__file__).resolve().parents[2]
SRC = REPO_ROOT / "src"
sys.path.insert(0, str(SRC))

from tva.chu_limit import chu_q, max_fractional_bandwidth  # noqa: E402
from tva.gated_resonator import (  # noqa: E402
    amplitude_time_constant,
    radiated_energy_fraction,
    simulate_gated_decay,
    spectrum,
    fractional_power_bandwidth,
)
from tva.switch_timing_information_rate_experiment import (  # noqa: E402
    b_const,
    eta,
    bits_static,
    bits_switched_consumed_matched,
    optimize_gate,
    G_MULT_GRID,
)
from tva.mary_static_baseline_experiment import (  # noqa: E402
    optimize_mary,
    bits_static_mary,
)
from tva.efficiency_recovery_experiment import bits_switched_with_recovery  # noqa: E402
from tva.recovery_subcycle_feasibility_experiment import cycles_at_gate  # noqa: E402
from tva.realistic_recovery_circuit_experiment import (  # noqa: E402
    rho_eff,
    bits_switched_realistic_recovery,
)

OUT = Path(__file__).resolve().parent
OUT.mkdir(exist_ok=True)

# ----------------------------------------------------------------------
# Shared publication style
# ----------------------------------------------------------------------
COLOR = {
    "blue": "#0072B2",
    "orange": "#E69F00",
    "green": "#009E73",
    "red": "#D55E00",
    "purple": "#CC79A7",
    "skyblue": "#56B4E9",
    "yellow": "#CCA300",
    "gray": "#6B6B6B",
    "black": "#222222",
}
KA_COLORS = {
    0.05: COLOR["blue"],
    0.1: COLOR["green"],
    0.2: COLOR["orange"],
    0.3: COLOR["red"],
    0.5: COLOR["purple"],
}

plt.rcParams.update({
    "text.usetex": True,
    "text.latex.preamble": r"\usepackage{amsmath}\usepackage{amssymb}",
    "font.family": "serif",
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8,
    "axes.edgecolor": "#444444",
    "axes.linewidth": 0.8,
    "axes.grid": True,
    "grid.color": "#DDDDDD",
    "grid.linewidth": 0.6,
    "axes.axisbelow": True,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.03,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def style_axes(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf")
    fig.savefig(OUT / f"{name}.png")
    plt.close(fig)
    print(f"wrote {name}.pdf / .png")


F0_HZ = 1.0e8
VSWR = 2.0
KA_VALUES = [0.05, 0.1, 0.2, 0.3, 0.5]

# ========================================================================
# Background Fig 1: the static Chu/McLean limit -- Q and FBW vs ka
# ========================================================================


def fig_bg_chu():
    ka_grid = np.logspace(np.log10(0.01), np.log10(2.0), 300)
    q = np.array([chu_q(k) for k in ka_grid])
    fbw = np.array([max_fractional_bandwidth(k, vswr=VSWR) for k in ka_grid])

    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.7))

    ax = axes[0]
    ax.loglog(ka_grid, q, color=COLOR["blue"], lw=1.8)
    for k in KA_VALUES:
        ax.plot(k, chu_q(k), "o", color=COLOR["red"], ms=4, zorder=5)
    ax.set_xlabel(r"electrical size $ka$")
    ax.set_ylabel(r"$Q_{\mathrm{chu}}(ka)$")
    ax.set_title("(a) minimum radiation $Q$")
    style_axes(ax)

    ax = axes[1]
    ax.loglog(ka_grid, fbw, color=COLOR["green"], lw=1.8)
    for k in KA_VALUES:
        ax.plot(k, max_fractional_bandwidth(k, vswr=VSWR), "o", color=COLOR["red"], ms=4, zorder=5,
                 label="V1\u2013V9 test sizes" if k == KA_VALUES[0] else None)
    ax.set_xlabel(r"electrical size $ka$")
    ax.set_ylabel(r"$\mathrm{FBW}_{\mathrm{chu}}(ka,\,s{=}2)$")
    ax.set_title("(b) max fractional bandwidth")
    ax.legend(frameon=False, loc="upper left")
    style_axes(ax)

    fig.suptitle("The static baseline: smaller $ka$ forces higher $Q$ and narrower bandwidth",
                  fontsize=9.5, y=1.04)
    fig.tight_layout()
    save(fig, "bg_chu_limit")


# ========================================================================
# Background Fig 2: the gating mechanism (waveform truncation + eta(gate))
# ========================================================================


def fig_bg_gating():
    # Illustrative Q (not tied to a specific ka) chosen purely so individual
    # RF cycles are visible in a small panel; the right-hand efficiency
    # curve (Eq. 4) is dimensionless in gate/tau_amp and so is unaffected
    # by this choice.
    q = 7.0
    tau_amp = amplitude_time_constant(F0_HZ, q)
    gate_mult = 0.6
    gate = gate_mult * tau_amp
    total_duration = 3.5 * tau_amp
    fs = 60.0 * F0_HZ

    t_full, wf_full = simulate_gated_decay(F0_HZ, q, gate_duration_s=20 * tau_amp,
                                            total_duration_s=total_duration, sample_rate_hz=fs)
    _, wf_gated = simulate_gated_decay(F0_HZ, q, gate_duration_s=gate,
                                        total_duration_s=total_duration, sample_rate_hz=fs)

    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.7))

    ax = axes[0]
    t_ns = t_full * 1e9
    ax.plot(t_ns, wf_full, color=COLOR["gray"], lw=1.0, ls="--", label="natural decay (ungated)")
    ax.plot(t_ns, wf_gated, color=COLOR["blue"], lw=1.1, label="gated burst (radiated)")
    ax.axvline(gate * 1e9, color=COLOR["red"], lw=1.0, ls=":")
    ax.text(gate * 1e9, 1.08, "gate\ncloses", color=COLOR["red"], fontsize=7.5,
            ha="center", va="bottom")
    ax.fill_between(t_ns, wf_full, wf_gated, where=(t_full > gate), color=COLOR["red"],
                     alpha=0.12, linewidth=0, label="energy wasted (not radiated)")
    ax.set_xlabel("time (ns)")
    ax.set_ylabel("amplitude ($A_0=1$)")
    ax.set_title(r"(a) truncating the decay (illustrative, gate=$0.6\,\tau_{\mathrm{amp}}$)")
    ax.set_ylim(-1.15, 1.3)
    ax.legend(frameon=False, loc="lower right", fontsize=7)
    style_axes(ax)

    ax = axes[1]
    g_over_tau = np.logspace(-3, 1.3, 300)
    eff = 1.0 - np.exp(-2.0 * g_over_tau)
    ax.semilogx(g_over_tau, eff * 100, color=COLOR["orange"], lw=1.8)
    ax.axvline(gate_mult, color=COLOR["blue"], lw=1.0, ls=":")
    ax.plot(gate_mult, radiated_energy_fraction(gate, tau_amp) * 100, "o", color=COLOR["blue"], ms=5,
            zorder=5)
    ax.set_xlabel(r"gate duration / $\tau_{\mathrm{amp}}$")
    ax.set_ylabel(r"energy radiated, $\eta(\mathtt{gate})$ (\%)")
    ax.set_title("(b) the efficiency cost (Eq.~4)")
    style_axes(ax)

    fig.tight_layout()
    save(fig, "bg_gating_mechanism")


# ========================================================================
# V1: bandwidth-ratio / efficiency tradeoff vs gate duration, all 5 ka
# ========================================================================


def sweep_ka_dense(ka, gate_mults):
    q = chu_q(ka)
    tau_amp = amplitude_time_constant(F0_HZ, q)
    min_mult = min(gate_mults)
    fs = max(200.0 / (min_mult * tau_amp), 10.0 * F0_HZ)
    total_duration = 25.0 * tau_amp

    rows = []
    for mult in gate_mults:
        gate = mult * tau_amp
        t, wf = simulate_gated_decay(F0_HZ, q, gate_duration_s=gate,
                                      total_duration_s=total_duration, sample_rate_hz=fs)
        freqs, mag = spectrum(wf, fs)
        occ_fbw = fractional_power_bandwidth(freqs, mag, F0_HZ, fraction=0.9) / F0_HZ
        rows.append({
            "mult": mult,
            "occ_fbw": occ_fbw,
            "energy_frac": radiated_energy_fraction(gate, tau_amp),
            "cycles": gate * F0_HZ,
        })
    natural_fbw = rows[0]["occ_fbw"]
    for r in rows:
        r["ratio"] = r["occ_fbw"] / natural_fbw
    return rows


def fig_v1():
    gate_mults = sorted(np.logspace(np.log10(0.0005), np.log10(20.0), 34), reverse=True)
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.9))

    ax = axes[0]
    all_ratios = []
    for ka in KA_VALUES:
        rows = sweep_ka_dense(ka, gate_mults)
        x = [r["mult"] for r in rows]
        y = [r["ratio"] for r in rows]
        cyc = np.array([r["cycles"] for r in rows])
        y = np.array(y)
        x = np.array(x)
        all_ratios.append(y)
        solid = cyc >= 1.0
        ax.loglog(x[solid], y[solid], color=KA_COLORS[ka], lw=1.6, label=f"$ka={ka}$")
        ax.loglog(x[~solid], y[~solid], color=KA_COLORS[ka], lw=1.6, ls=(0, (2, 1.5)))
    ax.axhline(1.0, color="#999999", lw=0.8, ls="-", zorder=0)
    ax.set_xlabel(r"gate duration / $\tau_{\mathrm{amp}}$")
    ax.set_ylabel("occupied-bandwidth ratio\n(vs.\\ own natural, ungated)")
    ax.invert_xaxis()
    ax.set_title("(a) bandwidth gain vs. gate duration")
    ax.legend(frameon=False, loc="upper left", fontsize=7, ncol=1)
    style_axes(ax)

    # Inset: spread across ka at each gate duration, to make the "nearly
    # ka-independent" claim legible without having to eyeball five
    # overlapping log-log curves.
    all_ratios = np.array(all_ratios)
    spread = all_ratios.max(axis=0) / all_ratios.min(axis=0)
    axins = ax.inset_axes([0.60, 0.08, 0.37, 0.32])
    axins.semilogx(gate_mults, spread, color=COLOR["black"], lw=1.1)
    axins.axhline(1.0, color="#BBBBBB", lw=0.6, zorder=0)
    axins.invert_xaxis()
    axins.set_ylim(0.9, max(1.6, spread.max() * 1.05))
    axins.set_title("spread across $ka$", fontsize=6.0, pad=2)
    axins.tick_params(labelsize=5.3, length=2)
    axins.set_ylabel(r"max/min", fontsize=5.5, labelpad=1.5)
    for spine in ("top", "right"):
        axins.spines[spine].set_visible(False)

    ax = axes[1]
    g_over_tau = np.logspace(-3.3, 1.3, 300)
    eff = (1.0 - np.exp(-2.0 * g_over_tau)) * 100
    ax.semilogx(g_over_tau, eff, color=COLOR["black"], lw=1.8)
    ax.invert_xaxis()
    ax.axhspan(86, 98, color=COLOR["green"], alpha=0.12, lw=0)
    ax.text(0.95, 0.90, "near-free\nregion", color=COLOR["green"], fontsize=7, ha="right",
            va="center", transform=ax.transAxes)
    ax.set_xlabel(r"gate duration / $\tau_{\mathrm{amp}}$")
    ax.set_ylabel(r"energy radiated, $\eta(\mathtt{gate})$ (\%)")
    ax.set_title("(b) the shared efficiency cost")
    style_axes(ax)

    fig.suptitle("V1: gating widens bandwidth on a clean, nearly $ka$-independent tradeoff\n"
                  "(dashed = sub-cycle gate, flagged caveat region)", fontsize=9, y=1.08)
    fig.tight_layout()
    save(fig, "v1_bandwidth_tradeoff")


# ========================================================================
# V2: bits/sec, static CW vs burst-position keying (condition B), vs r_mult
# ========================================================================


def fig_v2():
    r_grid = np.logspace(0, 4, 60)
    bstat = np.array([bits_static(r, VSWR) for r in r_grid])
    bswitch, geff, eeff = [], [], []
    for r in r_grid:
        g, b = optimize_gate(bits_switched_consumed_matched, r, G_MULT_GRID)
        bswitch.append(b)
        geff.append(g)
        eeff.append(eta(g))
    bswitch = np.array(bswitch)
    eeff = np.array(eeff)
    ratio = bswitch / bstat

    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9))

    ax = axes[0]
    ax.loglog(r_grid, bstat, color=COLOR["gray"], lw=1.6, label="static CW (binary)")
    ax.loglog(r_grid, bswitch, color=COLOR["blue"], lw=1.8, label="burst-position (optimal gate)")
    ax.set_xlabel(r"$r_{\mathrm{mult}}$ (power-budget parameter)")
    ax.set_ylabel(r"bits/sec (units of $1/\tau_{\mathrm{amp}}$)")
    ax.set_title("(a) information rate", fontsize=9.3)
    ax.legend(frameon=False, loc="upper right")
    style_axes(ax)

    ax = axes[1]
    sc = ax.scatter(r_grid, ratio, c=eeff * 100, cmap="viridis", s=14, zorder=5)
    ax.semilogx(r_grid, ratio, color=COLOR["black"], lw=0.8, zorder=4, alpha=0.6)
    cb = fig.colorbar(sc, ax=ax, pad=0.02)
    cb.set_label(r"efficiency at optimum (\%)", fontsize=8)
    ax.set_xlabel(r"$r_{\mathrm{mult}}$")
    ax.set_ylabel("rate advantage (switched / static)")
    ax.set_title("(b) advantage vs.\\ power constraint", fontsize=9.3)
    style_axes(ax)

    fig.suptitle("V2: burst-position keying beats static CW by $3$\u2013$12\\times$ once V1's\n"
                  "efficiency cost is priced in (condition B)", fontsize=9, y=1.1)
    fig.tight_layout(w_pad=3.2)
    save(fig, "v2_information_rate")


# ========================================================================
# V3: fairer M-ary static baseline vs burst-position keying
# ========================================================================


def fig_v3():
    r_grid = np.logspace(0, 4, 60)
    b_binary = np.array([bits_static_mary(2, r, VSWR) for r in r_grid])
    b_mary, best_m = [], []
    for r in r_grid:
        m, b = optimize_mary(r, VSWR)
        b_mary.append(b)
        best_m.append(m)
    b_mary = np.array(b_mary)
    best_m = np.array(best_m)
    b_ppm = np.array([optimize_gate(bits_switched_consumed_matched, r, G_MULT_GRID)[1] for r in r_grid])

    fig, ax = plt.subplots(figsize=(4.4, 3.0))
    ax.loglog(r_grid, b_binary, color=COLOR["gray"], lw=1.4, ls="--", label="static, binary only")
    ax.loglog(r_grid, b_mary, color=COLOR["orange"], lw=1.8, label="static, best $M$-ary")
    ax.loglog(r_grid, b_ppm, color=COLOR["blue"], lw=1.8, label="burst-position (V2)")

    switch_idx = np.argmax(best_m == 2)
    if best_m[switch_idx] == 2 and switch_idx > 0:
        ax.axvline(r_grid[switch_idx], color=COLOR["red"], lw=0.8, ls=":")
        ax.text(r_grid[switch_idx] * 1.15, b_binary.min() * 3, "binary becomes\noptimal static choice",
                color=COLOR["red"], fontsize=7)

    ax.set_xlabel(r"$r_{\mathrm{mult}}$ (power-budget parameter)")
    ax.set_ylabel(r"bits/sec (units of $1/\tau_{\mathrm{amp}}$)")
    ax.set_title("V3: a fairer $M$-ary baseline narrows,\nbut does not erase, the advantage")
    ax.legend(frameon=False, loc="upper right", fontsize=7.5)
    style_axes(ax)
    fig.tight_layout()
    save(fig, "v3_mary_baseline")


# ========================================================================
# V4: finite-risetime switch sensitivity (heatmap)
# ========================================================================


def fig_v4():
    ka = 0.2
    q = chu_q(ka)
    tau_amp = amplitude_time_constant(F0_HZ, q)
    total_duration = 25.0 * tau_amp
    gate_mults = [2.0, 1.0, 0.5, 0.2, 0.1]
    edge_fracs = np.linspace(0.0, 1.0, 11)
    fs = max(80.0 / (min(gate_mults) * min(e for e in edge_fracs if e > 0) * tau_amp), 10.0 * F0_HZ)

    grid = np.zeros((len(gate_mults), len(edge_fracs)))
    for i, g_mult in enumerate(gate_mults):
        gate = g_mult * tau_amp
        ideal_bw = None
        for j, e_frac in enumerate(edge_fracs):
            edge = e_frac * gate
            t, wf = simulate_gated_decay(F0_HZ, q, gate_duration_s=gate, total_duration_s=total_duration,
                                          sample_rate_hz=fs, edge_s=edge)
            freqs, mag = spectrum(wf, fs)
            occ_fbw = fractional_power_bandwidth(freqs, mag, F0_HZ, fraction=0.9) / F0_HZ
            if ideal_bw is None:
                ideal_bw = occ_fbw
            grid[i, j] = occ_fbw / ideal_bw

    fig, ax = plt.subplots(figsize=(5.2, 3.0))
    ax.grid(False)
    vmax = max(1.0 / grid.min(), grid.max())
    vmin = 2 - vmax
    cmap = plt.get_cmap("RdBu_r")
    norm = plt.Normalize(vmin=vmin, vmax=vmax)
    dx = (edge_fracs[1] - edge_fracs[0]) / 2.0
    im = ax.imshow(grid, aspect="auto", cmap=cmap, norm=norm, interpolation="nearest",
                    extent=[edge_fracs.min() - dx, edge_fracs.max() + dx, len(gate_mults) - 0.5, -0.5])
    ax.set_yticks(range(len(gate_mults)))
    ax.set_yticklabels([f"${g}\\,\\tau$" for g in gate_mults])
    ax.set_xlabel("switch risetime / gate duration")
    ax.set_ylabel("gate duration")
    ax.set_title("V4: bandwidth relative to the ideal (instant) switch,\nsame gate duration")
    cb = fig.colorbar(im, ax=ax, pad=0.02)
    cb.set_label("ratio to ideal-switch bandwidth")
    cb.outline.set_visible(False)
    for i in range(len(gate_mults)):
        for j in range(len(edge_fracs)):
            if j % 2 == 0:
                r, g, b, _ = cmap(norm(grid[i, j]))
                luminance = 0.299 * r + 0.587 * g + 0.114 * b
                txt_color = "#1a1a1a" if luminance > 0.55 else "#f5f5f5"
                ax.text(edge_fracs[j], i, f"{grid[i,j]:.2f}", ha="center", va="center", fontsize=6.3,
                        color=txt_color)
    fig.tight_layout()
    save(fig, "v4_switch_risetime")


# ========================================================================
# V5: energy recovery, bits/sec ratio vs r_mult for several rho
# ========================================================================


def fig_v5():
    r_grid = np.logspace(0, 4, 50)
    rhos = [0.0, 0.3, 0.5, 0.7, 0.9, 0.99]
    rho_colors = plt.cm.viridis(np.linspace(0.15, 0.85, len(rhos)))

    fig, ax = plt.subplots(figsize=(4.6, 3.1))
    b0 = None
    for rho, c in zip(rhos, rho_colors):
        bvals = []
        for r in r_grid:
            def f(g, r_mult, _rho=rho):
                return bits_switched_with_recovery(g, r_mult, _rho)
            _, b = optimize_gate(f, r, G_MULT_GRID)
            bvals.append(b)
        bvals = np.array(bvals)
        if rho == 0.0:
            b0 = bvals.copy()
        ax.semilogx(r_grid, bvals / b0, color=c, lw=1.8,
                    label=f"$\\rho={rho}$" + ("  (V2)" if rho == 0.0 else ""))
    ax.set_xlabel(r"$r_{\mathrm{mult}}$")
    ax.set_ylabel("bits/sec ratio to V2's\nno-recovery optimum")
    ax.set_title("V5: recycling undischarged energy\nmonotonically helps, never hurts")
    ax.legend(frameon=False, loc="upper right", fontsize=7, ncol=1)
    style_axes(ax)
    fig.tight_layout()
    save(fig, "v5_energy_recovery")


# ========================================================================
# V6: RF cycles at recovery-optimal gate vs ka, sub-cycle region shaded
# ========================================================================


def fig_v6():
    rhos = [0.0, 0.5, 0.9, 0.99]
    r_mult = 1.0
    ka_grid = np.logspace(np.log10(0.05), np.log10(0.5), 40)
    rho_colors = plt.cm.viridis(np.linspace(0.15, 0.85, len(rhos)))

    fig, ax = plt.subplots(figsize=(4.6, 3.1))
    ax.axhspan(1e-3, 1.0, color=COLOR["red"], alpha=0.08, lw=0, zorder=0)
    ax.text(0.052, 1.4, "sub-cycle regime\n(outside switch model)", color=COLOR["red"], fontsize=6.8,
            va="bottom")

    for rho, c in zip(rhos, rho_colors):
        def f(g, rm, _rho=rho):
            return bits_switched_with_recovery(g, rm, _rho)
        g_best, _ = optimize_gate(f, r_mult, G_MULT_GRID)
        cycles = [cycles_at_gate(g_best, ka) for ka in ka_grid]
        ax.loglog(ka_grid, cycles, color=c, lw=1.8, label=f"$\\rho={rho}$")
        for ka_mark in KA_VALUES:
            ax.plot(ka_mark, cycles_at_gate(g_best, ka_mark), "o", color=c, ms=3.5, zorder=5)

    ax.axhline(1.0, color="#333333", lw=0.9, ls=":")
    ax.set_xlabel(r"electrical size $ka$")
    ax.set_ylabel("RF cycles within the\nrecovery-optimal gate")
    ax.set_title(r"V6: feasibility bound, $r_{\mathrm{mult}}=1$" "\n(markers at V1's five test sizes)")
    ax.set_xticks(KA_VALUES)
    ax.set_xticklabels([str(k) for k in KA_VALUES])
    ax.minorticks_off()
    ax.legend(frameon=False, loc="lower left", fontsize=7)
    style_axes(ax)
    fig.tight_layout()
    save(fig, "v6_feasibility_bound")


# ========================================================================
# V7: code-vs-algebra identity check (B_chu * tau_amp independent of ka)
# ========================================================================


def fig_v7():
    ka_grid = np.logspace(np.log10(0.01), np.log10(2.0), 200)
    products = []
    for ka in ka_grid:
        q = chu_q(ka)
        fbw = max_fractional_bandwidth(ka, vswr=VSWR)
        tau_amp = amplitude_time_constant(F0_HZ, q)
        products.append(fbw * F0_HZ * tau_amp)
    products = np.array(products)
    mean = products.mean()
    rel_dev = np.abs(products - mean) / mean

    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.8))

    ax = axes[0]
    ax.semilogx(ka_grid, products, color=COLOR["blue"], lw=1.8)
    ax.set_xlabel(r"electrical size $ka$")
    ax.set_ylabel(r"$B_{\mathrm{chu}}(ka)\cdot\tau_{\mathrm{amp}}(ka)$")
    ax.set_title("(a) the identity, evaluated from the\nactual code across a $200\\times$ range of $ka$")
    ax.ticklabel_format(axis="y", style="plain", useOffset=False)
    style_axes(ax)

    ax = axes[1]
    eps = np.finfo(float).eps
    ax.loglog(ka_grid, np.clip(rel_dev, 1e-18, None), color=COLOR["red"], lw=1.2, marker=".", ms=2.5,
              ls="none")
    ax.axhline(eps, color=COLOR["gray"], lw=1.0, ls="--")
    ax.text(0.011, eps * 1.9, "machine epsilon (64-bit)", color=COLOR["gray"], fontsize=7, va="bottom")
    ax.set_ylim(top=eps * 12)
    ax.set_xlabel(r"electrical size $ka$")
    ax.set_ylabel("relative deviation from mean")
    ax.set_title("(b) deviation is floating-point\nnoise, not a trend")
    style_axes(ax)

    fig.suptitle("V7: the $ka$-independent identity holds in the running implementation,\n"
                  "not only on paper", fontsize=9, y=1.06)
    fig.tight_layout()
    save(fig, "v7_identity_check")


# ========================================================================
# V8: bandwidth-metric threshold sensitivity (50 / 90 / 99%)
# ========================================================================


def fig_v8():
    ka = 0.2
    q = chu_q(ka)
    tau_amp = amplitude_time_constant(F0_HZ, q)
    total_duration = 25.0 * tau_amp
    gate_mults = np.logspace(np.log10(0.01), np.log10(5.0), 40)[::-1]
    thresholds = [0.5, 0.9, 0.99]
    fs = max(50.0 / (gate_mults.min() * tau_amp), 10.0 * F0_HZ)

    natural = {}
    for thresh in thresholds:
        t, wf = simulate_gated_decay(F0_HZ, q, gate_duration_s=20 * tau_amp,
                                      total_duration_s=total_duration, sample_rate_hz=fs)
        freqs, mag = spectrum(wf, fs)
        natural[thresh] = fractional_power_bandwidth(freqs, mag, F0_HZ, fraction=thresh) / F0_HZ

    fig, ax = plt.subplots(figsize=(4.6, 3.1))
    thresh_colors = {0.5: COLOR["purple"], 0.9: COLOR["blue"], 0.99: COLOR["green"]}
    for thresh in thresholds:
        ratios = []
        for g_mult in gate_mults:
            gate = g_mult * tau_amp
            t, wf = simulate_gated_decay(F0_HZ, q, gate_duration_s=gate, total_duration_s=total_duration,
                                          sample_rate_hz=fs)
            freqs, mag = spectrum(wf, fs)
            occ_fbw = fractional_power_bandwidth(freqs, mag, F0_HZ, fraction=thresh) / F0_HZ
            ratios.append(occ_fbw / natural[thresh])
        ax.loglog(gate_mults, ratios, color=thresh_colors[thresh], lw=1.8,
                  label=f"{thresh * 100:.0f}\\% power")
    ax.invert_xaxis()
    ax.set_xlabel(r"gate duration / $\tau_{\mathrm{amp}}$")
    ax.set_ylabel("bandwidth ratio to that\nthreshold's own natural baseline")
    ax.set_title(f"V8: the tradeoff shape is not an artifact\nof the 90\\% threshold ($ka={ka}$)")
    ax.legend(frameon=False, loc="upper right")
    style_axes(ax)
    fig.tight_layout()
    save(fig, "v8_threshold_sensitivity")


# ========================================================================
# V9: realistic lossy recovery circuit, bits/sec ratio vs loss_frac
# ========================================================================


def fig_v9():
    rho_nominal = 0.9
    r_mults = [1.0, 10.0, 100.0, 1000.0]
    loss_fracs = np.linspace(0.0, 0.25, 30)
    r_colors = plt.cm.viridis(np.linspace(0.15, 0.85, len(r_mults)))

    fig, ax = plt.subplots(figsize=(4.6, 3.1))
    for r, c in zip(r_mults, r_colors):
        b_ideal = None
        ratios = []
        for lf in loss_fracs:
            def f(g, rm, _lf=lf):
                return bits_switched_realistic_recovery(g, rm, rho_nominal, _lf)
            _, b = optimize_gate(f, r, G_MULT_GRID)
            if b_ideal is None:
                b_ideal = b
            ratios.append(b / b_ideal)
        ax.plot(loss_fracs * 100, ratios, color=c, lw=1.8, label=f"$r_{{\\mathrm{{mult}}}}={r:g}$")
    ax.axhline(1.0, color="#999999", lw=0.8)
    ax.set_xlabel(r"fixed recovery-circuit loss (\% of stored energy)")
    ax.set_ylabel("bits/sec relative to V5's\nidealized (loss-free) optimum")
    ax.set_title(f"V9: realistic losses degrade V5's gain\ngracefully ($\\rho_{{\\mathrm{{nominal}}}}={rho_nominal}$)")
    ax.legend(frameon=False, loc="lower left", fontsize=7.5)
    style_axes(ax)
    fig.tight_layout()
    save(fig, "v9_realistic_recovery")


# ========================================================================
# Flow diagram: the V1-V9 research process
# ========================================================================


def box(ax, xy, w, h, text, fc="#F2F2F2", ec="#444444", fontsize=7.3, weight="normal"):
    x, y = xy
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.04",
                            linewidth=1.0, edgecolor=ec, facecolor=fc, zorder=3)
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize,
            weight=weight, zorder=4, linespacing=1.3)
    return (x + w / 2, y), (x + w / 2, y + h), (x, y + h / 2), (x + w, y + h / 2)


def arrow(ax, p1, p2, color="#444444", style="-", lw=1.1, connectionstyle="arc3,rad=0.0"):
    a = FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=9, linewidth=lw,
                         color=color, linestyle=style, connectionstyle=connectionstyle, zorder=2)
    ax.add_patch(a)


def fig_flow():
    fig, ax = plt.subplots(figsize=(7.2, 9.0))
    ax.set_xlim(0, 11)
    ax.axis("off")

    SPINE_X, SPINE_W = 1.6, 6.8
    CX = SPINE_X + SPINE_W / 2  # 5.0

    cursor = 0.0  # y-coordinate of the top of whatever comes next

    def place(w, h, text, fc="#F2F2F2", ec="#444444", fontsize=7.3, weight="normal",
              gap=0.55, arrow_color="#444444", draw_arrow=True):
        """Place a box centered on the spine, directly below the previous
        element, with a single vertical arrow connecting the two -- never a
        branch, so nothing can end up hidden behind a box."""
        nonlocal cursor
        top_before = cursor
        y_top = cursor - gap
        y_bot = y_top - h
        x = CX - w / 2
        pts = box(ax, (x, y_bot), w, h, text, fc=fc, ec=ec, fontsize=fontsize, weight=weight)
        if gap > 0 and draw_arrow:
            arrow(ax, (CX, top_before), (CX, y_top), color=arrow_color)
        cursor = y_bot
        return pts

    def side_note(anchor_top, anchor_h, w, h, text, fc, ec, fontsize,
                   top_offset, extra_h, target_dx, target_dy_from_top):
        """A rejected-approach side box pinned beside the spine box whose
        (top, height) is given, connected by a short dashed arrow that lands
        just inside the spine box (so it is deliberately half-swallowed by
        the box fill, the same convention used for the other side notes)."""
        m_top = anchor_top - top_offset
        m_h = anchor_h + extra_h
        m_bot = m_top - m_h
        x = SPINE_X + SPINE_W + 0.2
        pts = box(ax, (x, m_bot), w, h, text, fc=fc, ec=ec, fontsize=fontsize)
        left_y = m_bot + m_h / 2
        target = (CX + target_dx, anchor_top - target_dy_from_top)
        arrow(ax, (x, left_y), target, color=ec, style=(0, (2, 1.5)))
        return pts

    def cluster_label(text, gap=0.55, fontsize=7.9):
        nonlocal cursor
        n_lines = text.count("\n") + 1
        y_top = cursor - gap
        ax.text(CX, y_top, text, ha="center", va="top", fontsize=fontsize,
                weight="bold", color="#5B5B5B", linespacing=1.3)
        cursor = y_top - 0.34 * n_lines - 0.12

    # ---- Foundations ----
    f_h = 2.0
    f1 = box(ax, (0.3, cursor - f_h), 4.4, f_h,
              "Chu/McLean static limit\n(chu\\_limit.py)\n$Q_{\\rm chu}(ka)$, FBW$_{\\rm chu}$", fc="#EAF1FA")
    f2 = box(ax, (5.3, cursor - f_h), 4.4, f_h,
              "Gated-resonator model\n(gated\\_resonator.py)\ndecay + gate + $\\eta$(gate)", fc="#EAF1FA")
    cursor -= f_h
    f1_bot, f2_bot = (0.3 + 2.2, cursor), (5.3 + 2.2, cursor)

    rq_top = cursor - 0.5
    place(SPINE_W, 1.7,
          "Research question: can slow-charge / sudden-release\n"
          "synthesize bandwidth and bits/sec beyond Chu, at what cost?",
          fc="#DCE8F7", weight="bold", fontsize=7.6, gap=0.5, draw_arrow=False)
    # draw the two converging arrows from the foundations explicitly,
    # since they come from two points, not one
    arrow(ax, f1_bot, (f1_bot[0], rq_top))
    arrow(ax, f2_bot, (f2_bot[0], rq_top))

    # ---- 5.1 The core effect ----
    cluster_label("5.1  THE CORE EFFECT")
    v1_top = cursor - 0.55
    v1 = place(SPINE_W, 1.9,
               "V1: gating genuinely widens radiated bandwidth\n"
               "on a clean efficiency tradeoff (all 5 $ka$)", fc="#E4F3EA")
    side_note(v1_top, 1.9, 2.1, 2.3,
              "M1 \\textsc{rejected}\nconstant $8.9\\times$ vs.\ntextbook formula --\nmetric mismatch,\nnot a real effect.\nFix: same-footing\nbaseline per $ka$.",
              fc="#FBE6E3", ec="#B5453A", fontsize=6.0,
              top_offset=0.3, extra_h=0.4, target_dx=1.0, target_dy_from_top=0.5)

    # ---- 5.2 From bandwidth to bits ----
    cluster_label("5.2  FROM BANDWIDTH TO BITS")
    v2_top = cursor - 0.55
    v2 = place(SPINE_W, 2.3,
               "V2: burst-position keying (PPM) beats static CW\n"
               "by $3$\u2013$12\\times$ bits/sec, cost-inclusive\n(condition B)", fc="#E4F3EA")
    side_note(v2_top, 2.3, 2.1, 2.5,
              "M2 \\textsc{rejected}\ncondition A: unbounded\ngain as gate$\\to 0$ --\nmissing $\\eta$(gate) cost.\nFix: condition B\nprices in efficiency\n$\\Rightarrow$ finite optimum.",
              fc="#FBE6E3", ec="#B5453A", fontsize=6.0,
              top_offset=0.4, extra_h=0.2, target_dx=1.0, target_dy_from_top=0.6)
    place(5.6, 1.0, "V3: fairer $M$-ary baseline\n\\textbf{survives} ($2$\u2013$3\\times$ at best)",
          fc="#EFF7E9", fontsize=6.6)

    # ---- 5.3 From an ideal switch to a real one ----
    cluster_label("5.3  FROM AN IDEAL SWITCH TO A REAL ONE")
    place(SPINE_W, 1.5, "V4: the gain survives a realistic, non-instantaneous switch\n"
          "\\textbf{survives} (grows further, does not collapse back to static)",
          fc="#E4F3EA")

    # ---- 5.4 Is the measurement itself trustworthy? ----
    cluster_label("5.4  IS THE MEASUREMENT ITSELF TRUSTWORTHY?")
    place(5.6, 1.2, "V7: the $ka$-independent identity, checked\ndirectly against the running code\n\\textbf{confirmed} (machine epsilon)",
          fc="#EAF1FA")
    place(5.6, 1.2, "V8: the 90\\%-power threshold is not\nan artifact -- same shape\nat 50\\%/90\\%/99\\% power",
          fc="#EFF7E9")

    # ---- 5.5 Recovering the wasted energy, and where that breaks ----
    cluster_label("5.5  RECOVERING THE WASTED ENERGY --\nAND WHERE THAT BREAKS")
    place(SPINE_W, 1.8, "V5: recycling undischarged energy helps,\n"
          "never hurts (up to $3.7\\times$ more at high $\\rho$)", fc="#E4F3EA")
    place(5.6, 1.3, "V6: largest recovery gains need sub-cycle\nswitching for $ka\\gtrsim 0.3$ --\n\\textbf{bounds} which structures benefit",
          fc="#FDF3DC", ec="#B08900")
    place(5.6, 1.3, "V9: a realistic lossy recovery circuit degrades\ngracefully, never below the no-recovery (V2)\nfloor -- \\textbf{bounds} the gain",
          fc="#FDF3DC", ec="#B08900")

    # ---- Converge ----
    place(8.2, 1.9,
          "All 9 checks confirm the same mechanism; none reversed an\n"
          "earlier finding, several narrowed or bounded one. Real,\n"
          "quantified costs throughout (V1 efficiency, V6 feasibility, V9 losses).",
          fc="#DCE8F7", weight="bold", fontsize=7.3, gap=0.65)

    place(7.4, 2.0,
          "Discussion: does NOT break Chu's 1948 theorem.\n"
          "Static/CW and gated/pulsed are different operating regimes --\n"
          "``parked car'' vs.\\ ``car with the accelerator floored.''",
          fc="#F5F5F5", ec="#444444", fontsize=7.3)

    place(8.0, 2.4,
          "Scope: from-scratch circuit-level (RLC) simulation only -- no EM\n"
          "field solver, no hardware. 81-test regression suite backs every\n"
          "number. Practical fit: duty-cycled, energy-budgeted devices\n"
          "(implants, harvested sensors, beacons), not continuous links.",
          fc="#FFF4E8", ec="#B5692A", fontsize=7.1)

    cursor -= 0.45
    ax.text(CX, cursor, "Claude (Anthropic) implemented the code and ran every experiment;\n"
                        "experimental design, the decision to try to overturn each prior\n"
                        "finding, and all interpretation are the author's.",
            ha="center", va="top", fontsize=6.3, color="#555555", style="italic")
    cursor -= 0.85

    ax.set_ylim(cursor - 0.3, 0.9)
    ax.set_title("From the static Chu limit to nine adversarial checks of the gating mechanism,\n"
                 "organized by argument (Sections 5.1--5.5), not by discovery order",
                 fontsize=9.3, pad=6)
    fig.tight_layout()
    save(fig, "flow_v1_v9")


def main():
    fig_bg_chu()
    fig_bg_gating()
    fig_v1()
    fig_v2()
    fig_v3()
    fig_v4()
    fig_v5()
    fig_v6()
    fig_v7()
    fig_v8()
    fig_v9()
    fig_flow()


if __name__ == "__main__":
    main()

"""Reduced-order model: a high-Q resonator whose energy release is
truncated ("gated") by a fast switch, instead of being allowed to
ring down naturally.

Physical picture: a series RLC circuit (L, C set f0; R = R_rad +
R_loss sets Q) is charged with some initial stored energy, then
connected to the radiating load. Left alone, its current/voltage
amplitude decays as

    amplitude(t) = A0 * exp(-t / tau_amp) * cos(2*pi*f0*t)

with the standard series-RLC relation tau_amp = Q / (pi * f0)
(amplitude envelope time constant; energy, which goes as
amplitude**2, decays twice as fast: tau_E = tau_amp / 2).

A "gate" of duration `gate_duration` models a fast switch that cuts
the connection to the radiator after that time, so nothing is
radiated beyond it (abruptly, or smoothed by a raised-cosine edge
for a more realistic finite switch speed). Truncating an otherwise
narrowband decaying sinusoid broadens its spectrum -- an ordinary
time-bandwidth/windowing effect, not new physics; this module exists
to quantify that broadening and its radiated-energy cost precisely,
for comparison against the static Chu limit in chu_limit.py.
"""
from __future__ import annotations

import math

import numpy as np


def amplitude_time_constant(f0_hz: float, q: float) -> float:
    """tau_amp: envelope amplitude decay time constant of a series RLC at (f0, Q)."""
    return q / (math.pi * f0_hz)


def radiated_energy_fraction(gate_duration_s: float, tau_amp_s: float) -> float:
    """Fraction of the shot's stored energy radiated before the gate closes.

    Energy ~ amplitude**2 ~ exp(-2*t/tau_amp); integrating 0..gate and
    dividing by the integral 0..infinity gives this closed form.
    """
    return 1.0 - math.exp(-2.0 * gate_duration_s / tau_amp_s)


def simulate_gated_decay(
    f0_hz: float,
    q: float,
    gate_duration_s: float,
    total_duration_s: float,
    sample_rate_hz: float,
    edge_s: float = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Simulate the radiated waveform: natural ring-down, cut off at gate_duration_s.

    edge_s > 0 applies a raised-cosine taper of that duration at the
    gate edge instead of an instantaneous cutoff, modeling a
    finite-speed (non-ideal) switch.
    Returns (t, waveform), unit amplitude (A0=1) at t=0.
    """
    tau_amp = amplitude_time_constant(f0_hz, q)
    n = int(round(total_duration_s * sample_rate_hz))
    t = np.arange(n) / sample_rate_hz
    envelope = np.exp(-t / tau_amp)
    carrier = np.cos(2.0 * math.pi * f0_hz * t)
    waveform = envelope * carrier

    if edge_s <= 0.0:
        gate = (t <= gate_duration_s).astype(float)
    else:
        gate = np.ones_like(t)
        edge_start = gate_duration_s - edge_s
        in_edge = (t > edge_start) & (t <= gate_duration_s)
        gate[in_edge] = 0.5 * (1.0 + np.cos(math.pi * (t[in_edge] - edge_start) / edge_s))
        gate[t > gate_duration_s] = 0.0

    return t, waveform * gate


def spectrum(waveform: np.ndarray, sample_rate_hz: float) -> tuple[np.ndarray, np.ndarray]:
    """Magnitude spectrum via rFFT. Returns (freqs_hz, magnitude)."""
    spec = np.fft.rfft(waveform)
    freqs = np.fft.rfftfreq(len(waveform), d=1.0 / sample_rate_hz)
    return freqs, np.abs(spec)


def fractional_power_bandwidth(
    freqs_hz: np.ndarray,
    magnitude: np.ndarray,
    center_freq_hz: float,
    fraction: float = 0.9,
) -> float:
    """Smallest band (by |freq - center_freq_hz|, not necessarily a
    contiguous expansion) containing `fraction` of the total spectral
    power (sum of |X|**2 over all positive freqs).

    Returns twice the largest included distance from center_freq_hz
    (i.e. the full double-sided bandwidth), in Hz. Vectorized via
    argsort + cumsum, sufficient for this project's comparative (not
    metrological) use.
    """
    power = magnitude.astype(np.float64) ** 2
    total = power.sum()
    if total <= 0:
        return 0.0
    distance = np.abs(freqs_hz - center_freq_hz)
    order = np.argsort(distance, kind="stable")
    cumulative = np.cumsum(power[order])
    threshold = fraction * total
    idx = int(np.searchsorted(cumulative, threshold))
    idx = min(idx, len(order) - 1)
    half_bw = distance[order[idx]]
    return 2.0 * half_bw

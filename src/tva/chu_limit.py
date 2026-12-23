"""Chu/McLean fundamental limit for electrically small antennas.

Reference relations (textbook, not a claim of this project):
  Chu (1948) derived a lower bound on radiation Q for a lossless
  antenna enclosed in a sphere of radius a, in terms of ka
  (k = 2*pi/wavelength). McLean (1996) gave the commonly used closed
  form for the TM01/dominant mode:

      Q_chu(ka) = 1/ka + 1/(ka)**3

  The corresponding maximum fractional bandwidth at a given
  tolerable VSWR (s) is the standard matched-resonator relation:

      FBW(ka, s) = (s - 1) / (Q_chu(ka) * sqrt(s))

  These hold for ka << 1 (electrically small). This module is the
  static baseline everything else in this project is measured
  against.
"""
from __future__ import annotations

import math


def chu_q(ka: float) -> float:
    """McLean's closed-form lower bound on radiation Q, given ka."""
    if ka <= 0:
        raise ValueError("ka must be positive")
    return 1.0 / ka + 1.0 / ka ** 3


def max_fractional_bandwidth(ka: float, vswr: float = 2.0) -> float:
    """Max fractional bandwidth (FBW) at the Chu limit for given VSWR tolerance."""
    if vswr <= 1.0:
        raise ValueError("vswr must be > 1")
    q = chu_q(ka)
    return (vswr - 1.0) / (q * math.sqrt(vswr))


def max_bandwidth_hz(f0_hz: float, ka: float, vswr: float = 2.0) -> float:
    """Absolute max bandwidth in Hz for a resonator at f0_hz with electrical size ka."""
    return f0_hz * max_fractional_bandwidth(ka, vswr=vswr)

"""Execution schedules, a simple cost model and performance metrics."""
import numpy as np

def immediate(qty, n):
    s = np.zeros(n)
    s[0] = qty
    return s

def twap(qty, n):
    """Equal size every minute."""
    return np.full(n, qty / n)

def vwap(qty, profile):
    """Size follows the expected volume curve (built from PAST days only)."""
    profile = np.asarray(profile, dtype=float)
    return qty * profile / profile.sum()

def fill_prices(slices, price, volume, side, half_spread_bps=0.5, impact=0.1):
    """Bar price plus half-spread plus square-root market impact.
    These are modelling assumptions, not measured costs."""
    vol_bps = np.std(np.diff(np.log(price))) * 1e4
    participation = slices / np.maximum(volume, 1e-9)
    cost_bps = half_spread_bps + impact * vol_bps * np.sqrt(participation)
    return price * (1 + side * cost_bps / 1e4)

def slippage_bps(avg_fill, benchmark, side):
    """Positive = worse than the benchmark. side: +1 buy, -1 sell."""
    return side * (avg_fill - benchmark) / benchmark * 1e4

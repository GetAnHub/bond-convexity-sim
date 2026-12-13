"""Price, yield and closed-form risk measures for a set of cash flows.

With v = 1 / (1 + y/f) and t_k the time of cash flow k in coupon periods:

    dirty price  P     = sum CF_k v^t_k
    dP/dy              = -1/f   * sum t_k CF_k v^(t_k + 1)
    d2P/dy2            =  1/f^2 * sum t_k (t_k + 1) CF_k v^(t_k + 2)

Duration and convexity are measured on the dirty price, in years:

    modified duration  D = -(dP/dy) / P
    convexity          C =  (d2P/dy2) / P
    DV01                 = -(dP/dy) / 10_000   (price change per 1 bp, per 100 par)

Accrued interest does not depend on the yield, so the clean price curve has the
same slope and curvature as the dirty one.
"""

from __future__ import annotations

from dataclasses import dataclass

from .bond import CashFlows


@dataclass(frozen=True)
class Risk:
    yield_pct: float
    clean: float
    dirty: float
    accrued: float
    macaulay: float
    modified: float
    convexity: float
    dv01: float


def _check_yield(cf: CashFlows, y: float) -> None:
    if 1 + y / cf.frequency <= 0:
        raise ValueError("Yield is too negative for this coupon frequency.")


def dirty_price(cf: CashFlows, y: float) -> float:
    """Dirty price per 100 par at annual yield y (decimal, e.g. 0.035)."""
    _check_yield(cf, y)
    v = 1.0 / (1.0 + y / cf.frequency)
    return sum(a * v**t for t, a in zip(cf.times, cf.amounts))


def clean_price(cf: CashFlows, y: float) -> float:
    return dirty_price(cf, y) - cf.accrued


def _derivatives(cf: CashFlows, y: float) -> tuple[float, float, float]:
    _check_yield(cf, y)
    f = cf.frequency
    v = 1.0 / (1.0 + y / f)
    price = first = second = 0.0
    for t, a in zip(cf.times, cf.amounts):
        pv = a * v**t
        price += pv
        first -= t * pv * v / f
        second += t * (t + 1) * pv * v * v / (f * f)
    return price, first, second


def risk(cf: CashFlows, y: float) -> Risk:
    dirty, first, second = _derivatives(cf, y)
    modified = -first / dirty
    return Risk(
        yield_pct=y * 100,
        clean=dirty - cf.accrued,
        dirty=dirty,
        accrued=cf.accrued,
        macaulay=modified * (1 + y / cf.frequency),
        modified=modified,
        convexity=second / dirty,
        dv01=-first / 10_000,
    )


def solve_yield(cf: CashFlows, clean: float, tol: float = 1e-12) -> float:
    """Annual yield (decimal) that reprices the bond to the given clean price."""
    if clean <= 0:
        raise ValueError("Clean price must be positive.")
    target = clean + cf.accrued
    # -25% to +1000% covers any real bond and keeps v**t finite on century bonds.
    lo, hi = -0.25, 10.0

    if dirty_price(cf, hi) > target:
        raise ValueError("Price is too low to solve for a yield.")
    if dirty_price(cf, lo) < target:
        raise ValueError("Price is too high to solve for a yield.")

    # Newton from a sensible start, kept inside the bracket; bisection when it strays.
    y = 0.03
    for _ in range(200):
        price, first, _ = _derivatives(cf, y)
        diff = price - target
        if abs(diff) < tol:
            return y
        if diff > 0:
            lo = y
        else:
            hi = y
        step = diff / first if first else 0.0
        candidate = y - step
        y = candidate if lo < candidate < hi else (lo + hi) / 2
        if hi - lo < tol:
            return y
    return y

"""Everything the web page and the CLI show for one bond at one price."""

from __future__ import annotations

from dataclasses import asdict
from datetime import date

from .bond import PAR, Bond, cash_flows
from .pricing import clean_price, risk, solve_yield

SPAN_BP = 300
STEP_BP = 5
SCENARIO_SHOCKS_BP = (-300, -200, -100, -50, 50, 100, 200, 300)


def _point(cf, base, shock_bp: int) -> dict | None:
    """Price and risk at base yield + shock, plus the Taylor estimates."""
    dy = shock_bp / 10_000
    y = base.yield_pct / 100 + dy
    try:
        r = risk(cf, y)
    except (ValueError, OverflowError, ZeroDivisionError):
        return None
    duration_term = -base.modified * dy
    convexity_term = 0.5 * base.convexity * dy * dy
    return {
        "shock_bp": shock_bp,
        "yield": r.yield_pct,
        "clean": r.clean,
        "modified": r.modified,
        "convexity": r.convexity,
        # Estimates of the clean price from the base point. Accrued is fixed,
        # so a change in dirty price is the same change in clean price.
        "est_duration": base.clean + base.dirty * duration_term,
        "est_convexity": base.clean + base.dirty * (duration_term + convexity_term),
        # Returns relative to today's dirty price, the money actually paid.
        "change_pct": (r.dirty / base.dirty - 1) * 100,
        "change_duration_pct": duration_term * 100,
        "change_convexity_pct": (duration_term + convexity_term) * 100,
    }


def analyse(bond: Bond, settlement: date, clean: float, span_bp: int = SPAN_BP, step_bp: int = STEP_BP) -> dict:
    cf = cash_flows(bond, settlement)
    y = solve_yield(cf, clean)
    base = risk(cf, y)

    curve = [p for s in range(-span_bp, span_bp + 1, step_bp) if (p := _point(cf, base, s))]
    scenarios = [p for s in SCENARIO_SHOCKS_BP if (p := _point(cf, base, s))]

    years = (bond.maturity - settlement).days / 365.25
    return {
        "bond": {
            "name": bond.name,
            "par": PAR,
            "coupon_rate": bond.coupon_rate,
            "frequency": bond.frequency,
            "maturity": bond.maturity.isoformat(),
            "settlement": settlement.isoformat(),
            "previous_coupon": cf.previous_coupon.isoformat(),
            "next_coupon": cf.next_coupon.isoformat(),
            "coupons_left": len(cf.amounts),
            "years_to_maturity": years,
        },
        "figures": asdict(base),
        "curve": curve,
        "scenarios": scenarios,
        "span_bp": span_bp,
        "step_bp": step_bp,
    }


def price_at_yield(bond: Bond, settlement: date, yield_pct: float) -> float:
    """Clean price per 100 par at a given annual yield in percent."""
    return clean_price(cash_flows(bond, settlement), yield_pct / 100)

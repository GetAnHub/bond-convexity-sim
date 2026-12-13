"""Bond definition, coupon schedule and cash flows.

Conventions used throughout the package:

* Par (face) value is always 100. Every price is a percentage of par.
* Coupon rates and yields are quoted per annum; the yield compounds at the
  coupon frequency (the street / ICMA convention).
* The coupon schedule runs backwards from maturity in steps of 12/frequency
  months, keeping the maturity's day of month (clamped to short months).
* Accrued interest is ACT/ACT ICMA: the coupon times the share of the current
  coupon period that has elapsed at settlement.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date, datetime

PAR = 100.0
FREQUENCIES = (1, 2, 4, 12)


def parse_date(value: str | date) -> date:
    """Accept a date, an ISO string (YYYY-MM-DD) or DD/MM/YYYY."""
    if isinstance(value, date):
        return value
    text = str(value).strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unrecognised date '{value}'. Use YYYY-MM-DD or DD/MM/YYYY.")


def add_months(day: date, months: int, anchor_day: int) -> date:
    """Shift by whole months, landing on anchor_day or the month's last day."""
    index = day.year * 12 + (day.month - 1) + months
    year, month = divmod(index, 12)
    month += 1
    last = calendar.monthrange(year, month)[1]
    return date(year, month, min(anchor_day, last))


@dataclass(frozen=True)
class Bond:
    coupon_rate: float  # % per annum
    frequency: int  # coupons per year
    maturity: date
    name: str = ""

    def __post_init__(self):
        if self.frequency not in FREQUENCIES:
            raise ValueError(f"Coupon frequency must be one of {FREQUENCIES}.")
        if self.coupon_rate < 0:
            raise ValueError("Coupon rate cannot be negative.")

    @property
    def coupon(self) -> float:
        """Coupon paid each period, per 100 of par."""
        return self.coupon_rate / self.frequency

    @property
    def months_per_period(self) -> int:
        return 12 // self.frequency


@dataclass(frozen=True)
class CashFlows:
    """Future cash flows seen from a settlement date.

    times are in coupon periods from settlement: the first is the fraction of
    the current period still to run, then one more for each coupon after it.
    """

    settlement: date
    previous_coupon: date
    next_coupon: date
    dates: tuple[date, ...]
    times: tuple[float, ...]
    amounts: tuple[float, ...]
    frequency: int
    accrued: float


def coupon_dates(bond: Bond, settlement: date) -> tuple[date, list[date]]:
    """Return the last coupon date on or before settlement and all later ones."""
    if settlement >= bond.maturity:
        raise ValueError("Settlement must be before maturity.")
    step = bond.months_per_period
    future: list[date] = []
    k = 0
    current = bond.maturity
    while current > settlement:
        future.append(current)
        k += 1
        current = add_months(bond.maturity, -k * step, bond.maturity.day)
    future.reverse()
    return current, future


def cash_flows(bond: Bond, settlement: date) -> CashFlows:
    previous, future = coupon_dates(bond, settlement)
    next_coupon = future[0]
    period_days = (next_coupon - previous).days
    elapsed = (settlement - previous).days
    remaining = period_days - elapsed
    first = remaining / period_days

    times = tuple(first + k for k in range(len(future)))
    amounts = tuple(bond.coupon + (PAR if k == len(future) - 1 else 0.0) for k in range(len(future)))
    accrued = bond.coupon * elapsed / period_days
    return CashFlows(
        settlement=settlement,
        previous_coupon=previous,
        next_coupon=next_coupon,
        dates=tuple(future),
        times=times,
        amounts=amounts,
        frequency=bond.frequency,
        accrued=accrued,
    )

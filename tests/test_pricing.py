import math
from datetime import date

import pytest

from bondcalc import Bond, analyse, cash_flows, clean_price, dirty_price, risk, solve_yield


def btp():
    return Bond(2.45, 2, date(2033, 9, 1), name="BTP")


def test_priced_at_par_when_yield_equals_coupon_on_a_coupon_date():
    cf = cash_flows(Bond(5.0, 2, date(2030, 6, 15)), date(2025, 6, 15))
    assert cf.accrued == 0
    assert math.isclose(clean_price(cf, 0.05), 100.0, rel_tol=1e-12)


def test_textbook_price():
    # 4 semi-annual periods, 5% coupon, 4% yield, settled on a coupon date.
    cf = cash_flows(Bond(5.0, 2, date(2027, 1, 1)), date(2025, 1, 1))
    assert math.isclose(dirty_price(cf, 0.04), 101.903864, rel_tol=1e-6)


def test_schedule_runs_back_from_maturity_and_accrues_act_act():
    cf = cash_flows(btp(), date(2026, 1, 1))
    assert cf.previous_coupon == date(2025, 9, 1)
    assert cf.next_coupon == date(2026, 3, 1)
    assert cf.dates[-1] == date(2033, 9, 1)
    assert len(cf.dates) == 16
    assert math.isclose(cf.accrued, 1.225 * 122 / 181, rel_tol=1e-12)
    assert math.isclose(cf.times[0], 59 / 181, rel_tol=1e-12)


def test_end_of_month_maturity_clamps_short_months():
    cf = cash_flows(Bond(3.0, 4, date(2030, 8, 31)), date(2029, 12, 1))
    assert date(2030, 2, 28) in cf.dates
    assert date(2029, 11, 30) == cf.previous_coupon


@pytest.mark.parametrize("price", [57.61, 95.04, 100.0, 140.0])
def test_yield_round_trip(price):
    cf = cash_flows(btp(), date(2026, 1, 1))
    y = solve_yield(cf, price)
    assert math.isclose(clean_price(cf, y), price, rel_tol=1e-10)


def test_duration_and_convexity_match_finite_differences():
    cf = cash_flows(btp(), date(2026, 1, 1))
    y, h = 0.032, 1e-5
    r = risk(cf, y)
    up, mid, down = dirty_price(cf, y + h), dirty_price(cf, y), dirty_price(cf, y - h)
    assert math.isclose(r.modified, -(up - down) / (2 * h) / mid, rel_tol=1e-6)
    assert math.isclose(r.convexity, (up - 2 * mid + down) / (h * h) / mid, rel_tol=1e-4)
    assert math.isclose(r.dv01, r.modified * r.dirty / 10_000, rel_tol=1e-12)


def test_century_bond_solves():
    cf = cash_flows(Bond(2.1, 1, date(2117, 9, 20)), date(2026, 1, 1))
    y = solve_yield(cf, 57.61)
    assert 0.03 < y < 0.045


def test_bad_inputs_raise():
    with pytest.raises(ValueError):
        cash_flows(btp(), date(2034, 1, 1))
    with pytest.raises(ValueError):
        Bond(2.0, 3, date(2030, 1, 1))
    with pytest.raises(ValueError):
        solve_yield(cash_flows(btp(), date(2026, 1, 1)), -5)


def test_analysis_is_consistent():
    result = analyse(btp(), date(2026, 1, 1), 95.04)
    f = result["figures"]
    curve = {p["shock_bp"]: p for p in result["curve"]}
    zero = curve[0]
    assert math.isclose(zero["clean"], 95.04, rel_tol=1e-10)
    assert math.isclose(zero["yield"], f["yield_pct"], rel_tol=1e-12)
    assert zero["est_duration"] == zero["est_convexity"] == pytest.approx(95.04)
    # Positive convexity: the true price is never below the duration tangent.
    assert all(p["clean"] >= p["est_duration"] - 1e-9 for p in result["curve"])
    assert len(result["curve"]) == 2 * 300 // 5 + 1
    assert [s["shock_bp"] for s in result["scenarios"]] == [-300, -200, -100, -50, 50, 100, 200, 300]

import pytest

pytest.importorskip("flask")

from app import app  # noqa: E402


@pytest.fixture()
def client():
    app.config["TESTING"] = True
    return app.test_client()


def test_index_renders_presets(client):
    page = client.get("/")
    assert page.status_code == 200
    assert b"Btp Tf 2,45% St33 Eur" in page.data


def test_analyze_returns_figures(client):
    res = client.post(
        "/api/analyze",
        json={"coupon_rate": 2.45, "frequency": 2, "maturity": "2033-09-01", "settlement": "2026-01-01", "clean_price": 95.04},
    )
    assert res.status_code == 200
    data = res.get_json()
    assert data["bond"]["par"] == 100
    assert data["figures"]["yield_pct"] == pytest.approx(3.1842, abs=1e-4)
    assert len(data["curve"]) == 121


@pytest.mark.parametrize(
    "payload, message",
    [
        ({"coupon_rate": "x"}, "Coupon"),
        ({"coupon_rate": 2, "frequency": 2, "maturity": "2030-01-01", "settlement": "2031-01-01", "clean_price": 99}, "before maturity"),
        ({"coupon_rate": 2, "frequency": 3, "maturity": "2030-01-01", "settlement": "2026-01-01", "clean_price": 99}, "frequency"),
        ({"coupon_rate": 2, "frequency": 2, "maturity": "2030-01-01", "settlement": "2026-01-01", "clean_price": 0}, "Clean price"),
    ],
)
def test_analyze_rejects_bad_input(client, payload, message):
    res = client.post("/api/analyze", json=payload)
    assert res.status_code == 400
    assert message.lower() in res.get_json()["error"].lower()

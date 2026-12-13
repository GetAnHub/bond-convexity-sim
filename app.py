from __future__ import annotations

import json
import math
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from bondcalc import Bond, analyse, parse_date

app = Flask(__name__)

DATA_PATH = Path(__file__).resolve().parent / "data" / "bonds.json"


def load_presets() -> dict:
    if not DATA_PATH.exists():
        return {}
    with DATA_PATH.open(encoding="utf-8") as fh:
        return json.load(fh)


class InputError(ValueError):
    pass


def _number(payload: dict, key: str, label: str, cast=float):
    try:
        value = cast(payload.get(key))
    except (TypeError, ValueError):
        raise InputError(f"{label} is missing or not a number.") from None
    if isinstance(value, float) and not math.isfinite(value):
        raise InputError(f"{label} must be a finite number.")
    return value


def _date(payload: dict, key: str, label: str):
    try:
        return parse_date(payload.get(key) or "")
    except ValueError:
        raise InputError(f"{label} is missing or not a valid date.") from None


def build_analysis(payload: dict) -> dict:
    coupon = _number(payload, "coupon_rate", "Coupon")
    frequency = _number(payload, "frequency", "Frequency", int)
    maturity = _date(payload, "maturity", "Maturity")
    settlement = _date(payload, "settlement", "Settlement")
    price = _number(payload, "clean_price", "Clean price")

    if not 0 <= coupon <= 50:
        raise InputError("Coupon must be between 0% and 50%.")
    if not 0 < price <= 1000:
        raise InputError("Clean price must be above 0 and at most 1000 (% of par).")
    if settlement >= maturity:
        raise InputError("Settlement must be before maturity.")

    try:
        bond = Bond(coupon, frequency, maturity, name=str(payload.get("name") or ""))
        return analyse(bond, settlement, price)
    except ValueError as exc:
        raise InputError(str(exc)) from None


@app.route("/")
def index():
    return render_template("index.html", presets=load_presets())


@app.route("/api/analyze", methods=["POST"])
def analyze():
    payload = request.get_json(silent=True) or {}
    try:
        return jsonify(build_analysis(payload))
    except InputError as exc:
        return jsonify({"error": str(exc)}), 400


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

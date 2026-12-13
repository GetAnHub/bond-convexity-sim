# bond-convexity-sim

See how a fixed-coupon bond's price responds to yield moves, and how far the duration and convexity estimates are from the true price.

## Conventions

- Par is always 100. Prices are in % of par.
- You enter the **clean** (quoted) price. Accrued interest is ACT/ACT ICMA, and dirty = clean + accrued.
- The coupon schedule runs backwards from maturity. Discounting uses the ICMA convention, with a fractional first period.
- Modified duration, convexity and DV01 are closed-form and measured on the dirty price.

## Quick start

```bash
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000. Pick a preset from `data/bonds.json` or type a bond. Every change recalculates at once. Drag the yield shock slider, or drag on any chart, to move yields. The red line and the entry line under the price chart show:

- the true clean price at the shocked yield,
- the duration-only estimate (the tangent),
- the duration + convexity estimate (second order),
- the convexity gain (true price minus the tangent).

The shock scenarios table lists standard shocks from −300 to +300 bp. Select a row to apply it.

## Presets

`data/bonds.json` maps a bond name to its terms:

```json
{
  "Btp Tf 2,45% St33 Eur": {
    "coupon_rate": 2.45,
    "frequency": 2,
    "maturity": "2033-09-01",
    "settlement": "2026-01-01",
    "clean_price": 95.04
  }
}
```

`frequency` is coupons per year: 1, 2, 4 or 12. Dates can be `YYYY-MM-DD` or `DD/MM/YYYY`.

## Command line

```bash
python -m bondcalc analyze "Btp Tf 2,45% St33 Eur"
python -m bondcalc analyze "Btp Tf 2,45% St33 Eur" --price 96.5 --settlement 2026-03-15 --plot
```

By default it reads `data/bonds.json`. Use `--bonds` to point at another JSON or YAML file, for example `tests/data/sample_bond.yaml`. `--plot` and `--save-plot` need matplotlib.

## Tests

```bash
pip install pytest
pytest -q
```

## Code map

- `bondcalc/bond.py`: bond terms, coupon schedule, cash flows, accrued interest
- `bondcalc/pricing.py`: price, yield solver, duration, convexity, DV01
- `bondcalc/analysis.py`: the price-yield curve, estimates and scenarios used by the web page and the CLI
- `app.py`: Flask app and `/api/analyze`
- `templates/index.html`, `static/`: the page, with self-hosted fonts and hand-drawn SVG charts

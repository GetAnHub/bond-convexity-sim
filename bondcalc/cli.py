"""Command line: python -m bondcalc analyze <bond name> [options]."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .analysis import analyse
from .bond import Bond, parse_date

DEFAULT_BONDS = Path(__file__).resolve().parent.parent / "data" / "bonds.json"


def load_presets(path: Path) -> dict[str, dict]:
    """Read bond presets from JSON or YAML, keyed by bond name."""
    if not path.exists():
        raise FileNotFoundError(f"Bond file not found: {path}")
    with path.open(encoding="utf-8") as fh:
        if path.suffix.lower() in {".yaml", ".yml"}:
            try:
                import yaml
            except ImportError as exc:
                raise RuntimeError("PyYAML is required to read YAML bond files") from exc
            return yaml.safe_load(fh) or {}
        return json.load(fh)


def bond_from_preset(name: str, cfg: dict) -> Bond:
    return Bond(
        coupon_rate=float(cfg["coupon_rate"]),
        frequency=int(cfg.get("frequency", 1)),
        maturity=parse_date(cfg["maturity"]),
        name=name,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bondcalc", description="Bond yield, duration and convexity (par 100).")
    sub = parser.add_subparsers(dest="command", required=True)
    an = sub.add_parser("analyze", help="Analyse a bond from the presets file")
    an.add_argument("bond_name")
    an.add_argument("--bonds", type=Path, default=DEFAULT_BONDS, help="JSON or YAML presets file")
    an.add_argument("--price", type=float, help="Clean price, %% of par (default: preset)")
    an.add_argument("--settlement", help="Settlement date, YYYY-MM-DD or DD/MM/YYYY (default: preset)")
    an.add_argument("--plot", action="store_true", help="Show the price-yield chart (needs matplotlib)")
    an.add_argument("--save-plot", type=Path, help="Save the price-yield chart to this file")
    return parser


def _print(result: dict) -> None:
    b, f = result["bond"], result["figures"]
    print(f"{b['name']}  {b['coupon_rate']}%  x{b['frequency']}/yr  maturity {b['maturity']}  settlement {b['settlement']}")
    print(f"  Yield to maturity   {f['yield_pct']:9.4f} %")
    print(f"  Clean price         {f['clean']:9.4f}")
    print(f"  Accrued interest    {f['accrued']:9.4f}")
    print(f"  Dirty price         {f['dirty']:9.4f}")
    print(f"  Modified duration   {f['modified']:9.4f} yrs")
    print(f"  Convexity           {f['convexity']:9.4f}")
    print(f"  DV01 (per 100)      {f['dv01']:9.4f}")
    print()
    print(f"  {'shock':>7} {'yield':>8} {'price':>9} {'change':>8} {'dur only':>9} {'+convex':>9}")
    for s in result["scenarios"]:
        print(
            f"  {s['shock_bp']:+5d}bp {s['yield']:7.3f}% {s['clean']:9.3f} {s['change_pct']:+7.2f}%"
            f" {s['change_duration_pct']:+8.2f}% {s['change_convexity_pct']:+8.2f}%"
        )


def _plot(result: dict, show: bool, save: Path | None) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise RuntimeError("matplotlib is required for plotting") from exc
    c = result["curve"]
    x = [p["yield"] for p in c]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(x, [p["clean"] for p in c], color="#1b2433", lw=2, label="Price")
    ax.plot(x, [p["est_duration"] for p in c], color="#6f817a", lw=1.5, ls="--", label="Duration only")
    ax.plot(x, [p["est_convexity"] for p in c], color="#2f7d5b", lw=2, ls=":", label="Duration + convexity")
    lo = min(p["clean"] for p in c)
    hi = max(p["clean"] for p in c)
    ax.set_ylim(lo - (hi - lo) * 0.08, hi + (hi - lo) * 0.08)
    ax.axhline(100, color="#9aa8a2", lw=0.8)
    f = result["figures"]
    ax.plot([f["yield_pct"]], [f["clean"]], "o", mfc="white", mec="#c8312b", mew=2)
    ax.set_xlabel("Yield to maturity (%)")
    ax.set_ylabel("Clean price (% of par)")
    ax.set_title(result["bond"]["name"])
    ax.grid(alpha=0.3)
    ax.legend(frameon=False)
    if save:
        fig.savefig(save, dpi=150, bbox_inches="tight")
    if show:
        plt.show()


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    presets = load_presets(args.bonds)
    if args.bond_name not in presets:
        parser.error(f"Bond '{args.bond_name}' not found in {args.bonds}. Available: {', '.join(presets)}")
    cfg = presets[args.bond_name]
    try:
        bond = bond_from_preset(args.bond_name, cfg)
        settlement = parse_date(args.settlement or cfg["settlement"])
        price = args.price if args.price is not None else float(cfg["clean_price"])
        result = analyse(bond, settlement, price)
    except (KeyError, ValueError) as exc:
        parser.error(str(exc))
    _print(result)
    if args.plot or args.save_plot:
        _plot(result, args.plot, args.save_plot)
    return 0


if __name__ == "__main__":
    sys.exit(main())

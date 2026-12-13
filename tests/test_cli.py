import json

from bondcalc.cli import build_parser, main


def test_argument_parsing():
    args = build_parser().parse_args(["analyze", "test-bond", "--price", "99", "--settlement", "01/01/2030"])
    assert args.command == "analyze"
    assert args.bond_name == "test-bond"
    assert args.price == 99
    assert args.plot is False


def test_analyze_prints_figures(tmp_path, capsys):
    bonds = tmp_path / "bonds.json"
    bonds.write_text(
        json.dumps(
            {
                "TestBond": {
                    "coupon_rate": 5.0,
                    "frequency": 1,
                    "maturity": "2031-01-01",
                    "settlement": "2025-01-01",
                    "clean_price": 95.0,
                }
            }
        )
    )
    assert main(["analyze", "TestBond", "--bonds", str(bonds)]) == 0
    out = capsys.readouterr().out
    assert "Yield to maturity" in out
    assert "Convexity" in out


def test_yaml_presets(capsys):
    assert main(["analyze", "EuroBondExample", "--bonds", "tests/data/sample_bond.yaml"]) == 0
    assert "Modified duration" in capsys.readouterr().out

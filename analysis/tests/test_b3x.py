"""Version B3-X: the page quotes the model, the 90 of 100 target holds, and the extra weight stays inside what the wing is sized for."""
from pathlib import Path

PAGE = Path(__file__).parents[2] / "docs" / "version-b3x.md"


def quotes(b):
    for c in b["cases"]:
        yield f"| {c['name']} | {c['empty']:.0f} kg | {c['mtow']:.0f} kg | {100 * c['all_musts']:.0f} |"
    for x in b["look"]:
        yield f"| {x['item']} | {x['kg']:+.1f} kg | {1000 * x['plain']:.0f} | {1000 * x['shaped']:.0f} |"
    m = [x["static_margin_pct"] for x in b["balance"].values()]
    yield f"stability margin stays between {min(m):.0f} and {max(m):.0f} %"


def test_page_quotes_b3x(results):
    text = PAGE.read_text()
    assert not [q for q in quotes(results["b3x"]) if q not in text]


def test_target_weight_and_balance(results):
    b = results["b3x"]
    assert b["cases"][0]["all_musts"] >= 0.90
    assert b["mtow"] <= 940 and b["wing_limit_g"] >= 3.8
    assert all(x["static_margin_pct"] > 5 and x["behind_wheels_deg"] > 16 and x["mass"] <= b["mtow"] for x in b["balance"].values())


def test_limits_are_the_same_as_for_b3(results):
    a, b = (next(c for c in results[k]["cases"] if c["name"] == n) for k, n in (("b3", "B3"), ("b3x", "B3-X")))
    assert all(a[k]["must"] == b[k]["must"] for k in a if isinstance(a[k], dict) and "must" in a[k])

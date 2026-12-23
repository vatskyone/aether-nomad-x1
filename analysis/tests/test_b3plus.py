"""Version B3 Plus: the page quotes the model, and the claims against the Bearhawk Patrol hold."""
from pathlib import Path

PAGE = Path(__file__).parents[2] / "docs" / "version-b3-plus.md"
FULL = [("Take-off run, short grass", "grass", "{:.0f} m"), ("Take-off run, soft sand", "sand", "{:.0f} m"), ("Take-off run, hot mountain strip", "hot", "{:.0f} m"),
        ("Climb at sea level", "climb", "{:.1f} m/s"), ("Landing run, grass", "landing", "{:.0f} m"), ("Slowest speed, flaps down", "stall", "{:.0f} kt")]
OWN = [("Empty weight", "empty", "{:.0f} kg"), ("Useful load", "useful", "{:.0f} kg"), ("Cruise at 75 % power, 2,440 m", "kt75", "{:.0f} kt"), ("Fuel at 90 kt", "l100_90", "{:.1f} L/100 km")]


def quotes(b):
    three = [b["compare"][k] for k in ("patrol", "b3", "plus")]
    for name, key, f in OWN:
        yield f"| {name} | " + " | ".join(f.format(x[key]) for x in three) + " |"
    for name, key, f in FULL:
        yield f"| {name} | " + " | ".join(f.format(x["full"][key]) for x in three) + " |"
    for x in b["loads"]:
        yield f"| {x['name']} | " + " | ".join(f"{x[k][0]:.0f} L, {x[k][1]:.0f} nm" for k in ("patrol", "b3", "plus", "plus_heavy")) + " |"
    for x in b["ideas"]:
        yield f"| {x['name']} | {x['empty'] - b['empty']:+.0f} kg | {x['full']['hot']:.0f} m | {x['full']['climb']:.1f} m/s | {x['kt75']:.0f} kt | {x['trips'][2][1]:.0f} nm |"
    for x in b["cases"]:
        yield f"| {x['name']} | {x['empty']:.0f} kg | {100 * x['all_musts']:.0f} |"


def test_page_quotes_b3plus(results):
    text = PAGE.read_text()
    assert not [q for q in quotes(results["b3plus"]) if q not in text]


def test_where_it_beats_the_patrol(results):
    b = results["b3plus"]
    p, q = b["compare"]["patrol"], b["compare"]["plus"]
    assert q["full"]["landing"] < p["full"]["landing"] and q["full"]["stall"] < p["full"]["stall"]
    assert all(x["plus"][1] > x["patrol"][1] for x in b["loads"][:2]) and b["loads"][2]["plus"][1] < b["loads"][2]["patrol"][1]


def test_weight_and_balance(results):
    b = results["b3plus"]
    assert b["cases"][0]["all_musts"] >= 0.90 and b["cases"][1]["all_musts"] >= 0.90 and b["wing_limit_g"] >= 3.8
    assert all(x["static_margin_pct"] > 5 and x["behind_wheels_deg"] > 16 and x["mass"] <= b["mtow"] + 0.5 for x in b["balance"].values())


def test_weight_count(results):
    from concept import weights
    w, text = weights.study(), PAGE.read_text()
    assert abs(w["now_all"] - results["b3plus"]["empty"]) < 5 and w["before_all"] - w["now_all"] > 15
    assert all(f"| {g['name']} | {g['first']:.1f} kg | {g['before']:.1f} kg | {g['now']:.1f} kg |" in text for g in w["groups"])

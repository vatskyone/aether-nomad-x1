"""Version B2: the plan quotes land.py, and the layout keeps its promises."""
from pathlib import Path

import pytest

PLAN = Path(__file__).parents[2] / "docs" / "PLAN.md"


def quotes(r):
    u, five = r["uncertainty"], lambda x: f"{5 * round(x / 5):.0f}"
    pc = lambda x: f"{100 * x:.0f} %"
    for key, unit, d in (("stall_kt", " kt", 0), ("land_run", " m", 0), ("dirt_run", " m", 0), ("soft_sand", " m", 0), ("land_15m", " m", 0), ("high_run", " m", 0), ("climb", " m/s", 1),
                         ("high_climb", " m/s", 1), ("fast_kt", " kt", 0), ("l_100km", " L/100 km", 1), ("useful", " kg", 0), ("range_nm", " nm", 0)):
        v = u[key]
        yield f"| {v['p50']:.{d}f}{unit} | {v['p10']:.{d}f} to {v['p90']:.{d}f} | {v['must']:g} | {v['goal']:g} | {pc(v['chance_must'])} / {pc(v['chance_goal'])} |"
    yield f"about {100 * u['all_musts']:.0f} cases in 100"
    yield f"| **{r['empty']:.0f} kg** |"
    lever = {x["name"]: f"{100 * x['all_musts']:.0f}" for x in r["levers"]}
    for name, text in (("B2 as it is", "None"), ("25 kg heavier", "25 kg heavier"), ("Automatic propeller", "Automatic propeller"), ("20 kg less in bags", "20 kg less in bags"),
                       ("25 kg lighter", "25 kg lighter"), ("10 % less drag", "10 % less drag"), ("10 % less drag and 25 kg lighter", "10 % less drag and 25 kg lighter"),
                       ("All of these, with an automatic propeller", "The same, 20 kg less in bags and an automatic propeller")):
        yield f"| {text} | {lever[name]} |"
    for a in r["aids"]:
        yield f"| {a['full']['run']:.0f} | {a['light']['run']:.0f} | {a['full']['high']:.0f} |" if a["name"] != "40 kg left at home" else ""
    for e in r["engines"]:
        if not e["auto_prop"] and "916" not in e["name"]:
            yield f"{e['mtow']:.0f} kg"
            yield f"{e['l_100km']:.1f}"
    m = r["money"]
    yield f"about {1000 * round(m['thrifty'] / 1000):,.0f} dollars, a normal one about {1000 * round(m['likely'] / 1000):,.0f}"
    yield f"middle result is {1000 * round(m['p50'] / 1000):,.0f}"
    yield f"about {m['per_hour']['100']:.0f} dollars per hour** at 100 hours a year, with your own maintenance, and {m['per_hour']['50']:.0f} at 50"
    yield f"needs about {five(r['light_grass'])} m of grass"
    yield f"about {five(r['range_fast_nm'])} nm"
    yield f"against {r['cruise']['110']['l_100km']:.1f} at 110"


def test_plan_quotes_b2(results):
    text = PLAN.read_text()
    assert not [q for q in quotes(results["land"]) if q not in text]


def test_balance_and_ground(results):
    b = results["land"]["balance"]
    for name, x in b["loads"].items():
        assert x["static_margin_pct"] > 5 and x["behind_wheels_deg"] > 16 and 8 < x["tail_wheel_share"] < 22, name
    assert b["prop_clearance_level"] > 0.23


def test_tall_pilot_fits(results):
    c = results["land"]["cabin"]
    assert c["tall"]["head_room"] > 0.08 and c["sleeping_length"] >= 2.05


@pytest.mark.parametrize("name,low,high", [("Aviat Husky, small tyres", 0.55, 0.70), ("Aviat Husky, 31-inch tyres (one owner)", 0.75, 0.95)])
def test_b2_drag_lies_between_husky_versions(results, name, low, high):
    f = {x["name"]: x["f0"] for x in results["land"]["drag_check"]}
    assert low < f[name] < high
    assert f["Aviat Husky, small tyres"] < results["land"]["f0"] < f["Aviat Husky, 31-inch tyres (one owner)"]


def test_folded_tail_wheel_fits_inside_the_body():
    import math
    from concept import land as a
    t, dx, dz = math.radians(a.TAIL_TURN), a.TAIL_DOWN[0] - a.TAIL_PIVOT[0], a.TAIL_DOWN[1] - a.TAIL_PIVOT[1]
    x, z = a.TAIL_PIVOT[0] + dx * math.cos(t) - dz * math.sin(t), a.TAIL_PIVOT[1] + dx * math.sin(t) + dz * math.cos(t)
    belly = 0.76 + (x - 3.6) / 3.3 * 0.60
    assert z - a.TAIL_R > belly and z + a.TAIL_R < a.TAIL_Z

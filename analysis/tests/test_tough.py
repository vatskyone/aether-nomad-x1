"""The stronger B3 and the long-range B3 Plus: the page quotes the model, and the chosen design meets its own aims."""
from pathlib import Path

import numpy as np
import pytest

from concept import tough

PAGE = Path(__file__).parents[2] / "docs" / "stronger-b3.md"


def quotes(t):
    s, g = t["spars"], t["gear"]
    for r in s["rows"]:
        yield f"{r['mm'][0]:.1f} mm on top and bottom | {r['kg']:.0f} kg"
    for i, v in enumerate((3.2, 4.0, 4.5, 5.0)):
        a, b = g["now"][i], g["new"][i]
        yield f"| {v:.1f} m/s | {a['peak']:.1f} times{', hits the end' if a['bottoms'] else ''} | {b['peak']:.1f} times{', hits the end' if b['bottoms'] else ''} |"
    yield f"about {s['wood_alone_g']:.1f} G"
    yield f"about {s['drawn_breaks_g']:.1f} G"
    yield f"{t['long_g']:.1f} G at 1,000 kg"
    yield f"from about {t['gust']['now']:.0f} to {t['gust']['new']:.0f} kt"
    yield f"below about {t['gust']['new_strong']:.0f} kt"
    yield f"from about {t['side']['now']:.0f} to {t['side']['new']:.0f} kt"
    for i, x in enumerate(t["base"]["trips"]):
        p = t["plus"]["trips"][i]
        yield f"| {x['name']} | {x['l']:.0f} L, {x['nm']:.0f} nm | {p['l']:.0f} L, {p['nm']:.0f} nm |"
    for name, k, f in (("Empty weight", "empty", "{:.0f} kg"), ("Take-off run, short grass", "grass", "{:.0f} m"), ("Take-off run, hot mountain strip", "hot", "{:.0f} m"), ("Climb at sea level", "climb", "{:.1f} m/s")):
        yield f"| {name} | " + " | ".join(f.format(t[v][k]) for v in ("base", "plus")) + " |"
    yield f"falls to about {t['over']['plus']['trips'][2]['nm']:.0f} nm"
    yield f"With 15 kt of headwind it is about {t['wind']:.0f} nm"
    yield f"middle result is about {t['cases'][2]['range_nm']['p50']:.0f} nm"
    for name, a, b in tough.more_range():
        yield f"| {name} | {a:.0f} nm | {b:.0f} nm |"
    yield f"{100 * t['cases'][0]['all_musts']:.0f} of 100 cases for B3"
    yield f"{100 * t['cases'][2]['all_musts']:.0f} of 100 at 1,000 kg"
    for item, kg in t["steps"]:
        yield f"| {item} | {kg:+.1f} kg |"


def test_page_quotes_tough(results):
    text = PAGE.read_text()
    assert not [q for q in quotes(results["tough"]) if q not in text]


def test_beam_against_hand_formula():
    """A beam without strut push: evenly spread load on a cantilever gives w L^2 / 2. The strut moment must lie near that."""
    s = tough.spar(940, 4.4, 0.9, tough.section(**tough.FRONT), strut_y=tough.STRUT_Y)
    arm = tough.HALF - tough.STRUT_Y
    w = 0.5 * 4.4 * 1.5 * tough.G * 0.9 * (940 - tough.WING_KG) / tough.HALF
    assert 0.75 < s["moment"] / (w * arm**2 / 2) < 1.05


def test_drop_against_energy():
    """The body cannot stop in less distance than a constant force of the same peak would need."""
    for v in (3.2, 4.0, 4.5):
        r = tough.drop(v, 940, **tough.GEAR_NEW)
        shortest = v**2 / (2 * tough.G * (r["peak"] - 1 / 3))
        assert shortest < tough.GEAR_NEW["up"] + tough.GEAR_NEW["down"] + 0.15


def test_aims(results):
    t = results["tough"]
    assert t["spars"]["wood_alone_g"] >= 4.4 and max(r["worst"] for r in t["spars"]["rows"]) <= 0.9 and t["strut"]["long_jury"] < 0.7
    assert not any(x["bottoms"] for x in t["gear"]["new"][:3]) and t["gear"]["new"][2]["body_g"] < 5.0
    assert min(x["nm"] for x in t["plus"]["trips"][:2]) > 1000 and t["cases"][0]["all_musts"] >= 0.85
    assert all(x["static_margin_pct"] > 5 for x in t["balance"].values())


@pytest.mark.xfail(strict=True, reason="aim missed since the interior added 27 kg: see docs/interior.md")
def test_aim_full_bags_1000_nm(results):
    assert results["tough"]["plus"]["trips"][2]["nm"] > 1000


@pytest.mark.xfail(strict=True, reason="aim missed since the interior added 27 kg: see docs/interior.md")
def test_aim_95_of_100_cases(results):
    assert results["tough"]["cases"][0]["all_musts"] >= 0.95


def test_interior_page_quotes_the_model():
    text = (PAGE.parent / "interior.md").read_text()
    for name, kg in tough.CABIN:
        assert f"| {name} | +{1.08 * kg:.1f} kg |" in text
    for x in tough.short_runs():
        assert f"| {x['name']} | " + " | ".join(f"{x[k]:.0f}" for k in ("now", "turbo", "wind", "slats", "best")) + " |" in text
    assert f"{tough.BASE_EMPTY:.0f} kg empty" in text and f"{tough.PLUS_EMPTY:.0f} kg" in text


def test_turbo_alone_does_not_reach_120_feet():
    assert min(x["turbo_wind"] for x in tough.short_runs()) > 120

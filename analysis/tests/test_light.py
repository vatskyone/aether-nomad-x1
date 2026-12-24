"""Checks for the lighter version: beams, struts, slats and the page that quotes them."""
from pathlib import Path

from concept import light, tough
from concept.core import G

PAGE = Path(__file__).parents[2] / "docs" / "lighter-b3.md"


def test_beams_hold_with_two_loose_rods():
    for which in light.BEAMS:
        for lost in (0, 1, 2):
            c = light.check(which, lost=lost)
            assert max(c["rods"], c["wood"], c["web"]) < 0.9
    c = light.check("front", tough.LONG_MASS, tough.long_g(), tough.TANK_KG)
    assert max(c["rods"], c["wood"], c["web"]) < 0.9


def test_wood_alone_is_not_enough():
    """The page says so in plain words: without the rods the beam fails below the highest flight load."""
    assert light.check("front", n=tough.LIMIT_G / 1.5, lost=light.BEAMS["front"]["rods"])["wood"] > 1


def test_moment_matches_the_older_wing_study():
    c, s = light.check("front"), tough.spar(940, 4.4, 0.9, tough.section(**tough.FRONT), strut_y=tough.STRUT_Y)
    b = light.BEAMS["front"]
    sec = light.beam("front", b["rods"], b["web"])
    assert abs(light.strain_use(sec, s["moment"], 1000 * s["push_kn"])[1] / c["wood"] - 1) < 0.08


def test_saving_kept_back():
    """The list takes less than the formulas give, because bolt blocks and end fittings weigh something."""
    saved = sum(c["old_pair"] - c["kg_pair"] for c in map(light.check, light.BEAMS))
    assert 1.0 < saved + dict(tough.LIGHTER)["Wing beams with bought carbon rods at the edges and a birch plywood web"] < 3.0
    s = light.struts()
    assert max(s[k][x] for k in ("front", "rear") for x in ("buckle", "pull")) < 0.75 and s["tubes_old"] - s["tubes_new"] > 3.5


def test_strut_tails_are_counted():
    d = light.strut_drag()
    assert d["tails"] <= d["counted"] < 0.1 * d["bare"] + 0.01


def test_page_quotes_the_model(results):
    text = PAGE.read_text()
    for x in results["light"]["slats"]:
        assert f"| {x['name']} | +{x['kg']:.0f} kg | {x['stall']:.1f} kt | {x['full']:.0f} ft | {x['pair']:.0f} ft | {x['fast']:.0f} kt | {x['nm']:.0f} nm |" in text
    for x in light.short_runs():
        assert f"| {x['name']} | " + " | ".join(f"{x[k]:.0f}" for k in ("now", "turbo", "wind", "slats", "best")) + " |" in text
    for name, kg in tough.LIGHTER:
        assert f"| {name} | {kg:+.1f} kg |" in text
    assert f"{tough.BASE_EMPTY:.0f} kg empty" in text and f"{results['tough']['cases'][0]['all_musts']:.0%}".replace("%", " %") in text

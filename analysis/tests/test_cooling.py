"""Engine cooling: a measured aircraft, limits that the drawn cover must keep, and the page that quotes them."""
from pathlib import Path

import pytest

from concept import cooling as c

PAGE = Path(__file__).parents[2] / "docs" / "cooling.md"


@pytest.fixture(scope="module")
def study():
    return c.study()


def test_formula_against_a_measured_super_cub(study):
    """Owner's readings: 3.2 inches of water, 465 F at the heads."""
    assert study["cub"] == pytest.approx(241, abs=8)


def test_more_air_cools_and_more_power_heats():
    assert c.head(800, 119, 20, c.RICH) < c.head(600, 119, 20, c.RICH) < c.head(600, 119, 40, c.RICH)
    assert c.head(600, 90, 20, c.RICH) < c.head(600, 119, 20, c.RICH)


def test_drawn_cover_stays_below_the_limits(study):
    hot = study["rows"]["climb at 80 kt, 38 C"]
    assert hot["head"] < c.RED - 8 and hot["oil"] < 118
    assert study["rows"]["best climb, standard day"]["head"] < c.RED - 12
    assert all(r["head"] <= c.RED + 1 for r in study["spread"].values())
    assert all(r["head"] < 245 for r in study["level"].values())
    assert study["steep_minutes"] > 3


def test_first_cover_was_too_hot(study):
    assert min(r["head"] for r in study["old"].values()) > 350


def test_performance_counts_enough_drag(study):
    assert study["drag_shut"] < study["drag_open"] < study["counted"]


def test_page_quotes_the_model(study):
    text, r, s, l = PAGE.read_text(), study["rows"], study["spread"], study["level"]
    line = lambda n, x: f"{n} | {x['inch']:.1f} in | {x['head']:.0f} °C | {x['oil']:.0f} °C |"
    for q in (line(f"| Best climb, {r['best climb, standard day']['kt']:.0f} kt, 15 °C day", r["best climb, standard day"]), line(f"| Best climb, {r['best climb, 38 C']['kt']:.0f} kt, 38 °C day", r["best climb, 38 C"]),
              line(f"| Steep climb, {r['steep climb, 38 C']['kt']:.0f} kt, 38 °C day", r["steep climb, 38 C"]), line("| From a strip at 2,000 m, 22 °C", r["strip at 2,000 m, 22 C"]),
              line("| B3 Plus at full weight, 38 °C day", r["B3 Plus at 1,045 kg, 38 C"]), line(f"| On floats, {r['on floats, 38 C']['kt']:.0f} kt, 38 °C day", r["on floats, 38 C"]),
              f"**{r['climb at 80 kt, 38 C']['head']:.0f} °C** | {r['climb at 80 kt, 38 C']['oil']:.0f} °C", f"| Propeller blows less air in than I think | {s['propeller blows less']['head']:.0f} °C |",
              f"| Rubber strips worn | {s['worn seals']['head']:.0f} °C |", f"| Flap forgotten shut | {s['flap left shut']['head']:.0f} °C |", f"| Nine tenths of the power | {s['nine tenths of the power']['head']:.0f} °C |",
              f"{l['107 kt at 2,440 m']['head']:.0f} °C, or {l['107 kt at 2,440 m, 20 C warmer']['head']:.0f} °C", f"it would be {l['107 kt at 2,440 m, 20 C warmer, flap open']['head']:.0f} °C", f"At 90 kt it is {l['90 kt at 2,440 m']['head']:.0f} °C",
              f"about {study['drag_shut']:.3f} m² of drag area, open {study['drag_open']:.3f}", f"already count {study['counted']:.3f}", f"after about {study['steep_minutes']:.0f} minutes", f"in about {study['standing_minutes']:.0f} minutes",
              f"falls from {r['best climb, 38 C']['rate']:.1f} to {r['climb at 80 kt, 38 C']['rate']:.1f} m/s", f"gives {study['cub']:.0f} °C"):
        assert q in text, q

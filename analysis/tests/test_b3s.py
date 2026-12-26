"""Version B3-S: the page quotes the model, and the floats keep their basic promises on paper."""
from pathlib import Path

import pytest

from concept import b3s

PAGE = Path(__file__).parents[2] / "docs" / "version-b3s.md"
RUNS = {"Full weight, sea level": {}, "The same, with a third more water drag": dict(worse=1.33 * b3s.WATER_FACTOR), "800 kg, sea level": dict(m=800),
        "Full weight, lake at 1,500 m": dict(h=1500), "Full weight, lake at 1,500 m, 20 °C warmer": dict(h=1500, hot=20), "800 kg, lake at 1,500 m, 20 °C warmer": dict(m=800, h=1500, hot=20)}


def test_page_quotes_weights_runs_and_landing():
    text = PAGE.read_text()
    for name, k in RUNS.items():
        r = b3s.run(**k)
        assert f"| {name} | {r['run']:.0f} m | {r['over']:.0f} m |" in text
    s = b3s.stop()
    assert f"about {s['run']:.0f} m on the water, or {s['over']:.0f} m" in text
    assert f"| {b3s.t.BASE_EMPTY:.0f} kg | {b3s.EMPTY:.0f} kg |" in text and f"| {b3s.M - b3s.EMPTY:.0f} kg |" in text
    assert f"{b3s.FLOAT_L:.0f} litres each" in text


def test_page_quotes_balance():
    text, s = PAGE.read_text(), b3s.stability()
    name = "two people, full bags, fuel to 980 kg"
    assert f"falls to {s['margins'][name]:.1f} %" in text and f"it is {s['margins'][name + ', 20 kg of it in the floats']:.1f} %" in text
    assert f"({s['fin']:.2f} m²)" in text
    assert s["drawn"] == pytest.approx(s["fin"], abs=0.01)


def test_method_repeats_the_nasa_examples():
    for r in b3s.nasa_check().values():
        assert r["run_ft"] == pytest.approx(r["nasa_ft"], rel=0.05)


def test_floats_carry_enough_and_frame_is_inside_its_limits():
    assert 2 * b3s.FLOAT_L >= (1 + b3s.RESERVE) * b3s.M and b3s.BEAM >= b3s.beam_for()
    f = b3s.frame()
    assert all(w["used"] < 1 for w in f["worst"].values()) and f["bolt_used"] < 0.5

from pathlib import Path

import pytest

from concept import bought as b, frame, tough as t

PAGE = (Path(__file__).parents[2] / "docs" / "lighter-b3.md").read_text()


@pytest.fixture(scope="module")
def s():
    return b.study()


def test_wheels_carry_and_stop_both_models(s):
    for w in s["wheels"].values():
        assert w["load"] < 0.8 and w["energy"] < 0.7 and w["slows"] > 0.35
    assert s["wheels"]["B3 Plus"]["load"] > s["wheels"]["B3"]["load"]


def test_thin_axle_end(s):
    assert s["axle"]["used"] < 1 and s["axle"]["landings"] > 40000


def test_frame_is_checked_for_the_real_pull(s):
    assert s["chute"]["red"] < s["chute"]["dive"] <= s["chute"]["counted"]
    assert b.CHUTE["most"] >= t.LONG_MASS


def test_weight_list_matches_the_drawing(s):
    k, listed = s["kg"], [x * t.b2.GROWTH for _, x in t.BOUGHT]
    assert listed[0] == pytest.approx(k["wheels"] + k["axle"] + k["bracket"], abs=0.05)
    assert listed[1] == pytest.approx(k["chute"], abs=0.05)
    assert dict((n, kg) for n, kg, *_ in frame.WEIGHTS)["parachute"] == pytest.approx(b.chute_kg(), abs=0.05)


def test_page(s):
    a, c = s["wheels"]["B3"], s["wheels"]["B3 Plus"]
    for q in (f"| Weight on one wheel | {100 * a['load']:.0f} % | {100 * c['load']:.0f} % |", f"stop from the landing speed | {100 * a['energy']:.0f} % | {100 * c['energy']:.0f} % |",
              f"| 17.6 kg | {2 * b.WHEEL['kg']:.1f} kg |", f"| 28.6 kg | {b.chute_kg():.1f} kg |", f"uses {100 * s['axle']['used']:.0f} % of its strength", f"| 88.7 kg | {t.FRAME_WELDED:.1f} kg |"):
        assert q in PAGE, q

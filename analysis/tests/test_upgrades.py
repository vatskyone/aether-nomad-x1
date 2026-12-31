from pathlib import Path

import pytest

from concept import clearance as c, levers, tough as t, upgrades as u

PAGE = (Path(__file__).parents[2] / "docs" / "landing-controls-turbo.md").read_text()


def test_harder_landing_without_metal_on_metal():
    old, new = t.drop(t.HARD_SINK, t.FULL, dt=1e-4, **t.GEAR_FIRST), t.drop(t.HARD_SINK, t.FULL, dt=1e-4, **t.GEAR_NEW)
    assert old["bottoms"] and not new["bottoms"] and new["peak"] < 5.0
    assert t.drop(5.3, t.LONG_MASS, dt=1e-4, **t.GEAR_NEW)["peak"] * t.LONG_MASS < new["peak"] * t.FULL        # B3 Plus with full tanks, 5.3 m/s


def test_large_flap_angles_brake_but_do_not_lift():
    a = {d: u.flap(d) for d in u.FLAP_CL}
    assert a[80]["stall"] > a[40]["stall"] and a[80]["climb"] < 0.6 * a[40]["climb"] and a[60]["slope"] > a[40]["slope"] + 2


def test_package_is_better_where_it_should_be():
    old, new = u.row(t.BASE, t.BASE_EMPTY), u.row(u.AIRCRAFT, u.EMPTY)
    assert new["stall"] < old["stall"] - 0.4 and new["run"] < old["run"] and new["ceiling"] > old["ceiling"] + 400 and new["nm"] > 500
    assert u.NEW_G * 940 / u.NEW_FULL > 1.2 * t.FULL_G


def test_turbo_helps_high_up_and_not_at_sea_level():
    a, b = u.turbo()["without"], u.turbo()["fitted"]
    page = [l for l in PAGE.splitlines() if l.startswith("| ")]
    for k, line in (("sea", "Climb at sea level"), ("high", "Climb at 1,500 m")):
        assert f"| {a[k]:.1f} m/s | {b[k]:.1f} m/s |" in next(l for l in page if line in l)
    assert b["sea"] <= a["sea"] + 0.01 and b["high"] > 1.3 * a["high"] and b["ceiling"] > a["ceiling"] + 5000


@pytest.fixture(scope="module")
def gaps():
    """Smallest gap under the propeller for each kind of ground and nose angle, at 5.5 m/s and 18 m/s."""
    return c.table(c.NOW)


ROWS = {"Flat": ["flat"], "Waves of 10 cm, every 1.5": ["waves of 10 cm every 1.5 m"], "Waves of 10 cm, every 2.5": ["waves of 10 cm every 2.5 m"], "Waves of 10 cm, every 4": ["waves of 10 cm every 4 m"],
        "Waves of 10 cm, every 6 or 9": ["waves of 10 cm every 6 m", "waves of 10 cm every 9 m"], "Waves of 15 cm, every 4": ["waves of 15 cm every 4 m"], "Waves of 15 cm, every 7": ["waves of 15 cm every 7 m"],
        "One ditch": ["one ditch, 15 cm deep, 1.2 m long"], "One hump": ["one hump, 15 cm high, 1 m long"]}


def test_propeller_gaps_on_the_page(gaps):
    for label, tracks in ROWS.items():
        cells = next(l for l in PAGE.splitlines() if l.startswith("| " + label)).replace("*", "").split("|")[2:6]
        for cell, pitch in zip(cells, (-2.0, 0.0, 4.0, 11.0)):
            assert float(cell.split()[0]) == pytest.approx(100 * min(gaps["gap"][k, pitch] for k in tracks), abs=0.7), (label, pitch)
    assert f"| {100 * c.rest(c.FIRST, t.FULL):.0f} cm | {100 * gaps['level']:.0f} cm |" in PAGE


def test_propeller_stays_clear_with_the_tail_low(gaps):
    low = min(g for (_, pitch), g in gaps["gap"].items() if pitch >= 4)
    assert 0.12 < low < 0.20                                               # the page says 16 cm, requirement L-67 asks for 10
    assert sum(g < 0 for g in gaps["gap"].values()) == 3                   # and it says plainly that a low nose can still hit
    assert sum(g < 0 for g in c.table(c.FIRST)["gap"].values()) == 12


def test_levers_and_sticks():
    s = levers.sticks()
    assert max(s["stick"], s["cross_tube"], s["rod"]) < 1 and "about 98 %" in PAGE and round(100 * s["cross_tube"]) == 98
    assert 170 < levers.flap_pull(50) < 196 and levers.flap_pull(45) < levers.flap_pull(50)                # the page says 18 kg, L-69 allows 20
    r = levers.reach()
    assert r["need"] < r["have"]

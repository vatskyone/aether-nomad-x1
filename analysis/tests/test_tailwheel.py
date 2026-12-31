"""The tail wheel of B3: suspension, lock, leg strength, folding by hand and falling out by itself."""
import math
from pathlib import Path

import numpy as np
import pytest

from concept import frame, tailwheel as w
from concept import tough as t

PAGE = Path(__file__).parents[2] / "docs" / "tail-wheel.md"


def small(name):
    v = w.small_parts()[name]
    return v[0] if isinstance(v, tuple) else v


def test_the_lock_is_past_the_straight_line_over_the_whole_suspension_travel():
    # As long as the knee stands on the stop side of the line from the damper to the elbow, a push on the wheel presses the link onto its stop.
    _, _, angles = w.travel()
    arm = [w.locked(a)["arm"] for a in angles]    # mm: distance from the elbow to the line of push
    assert min(arm) > 3


def test_the_suspension_never_reaches_the_end_of_its_stroke():
    for c in (dict(sink=4.4), dict(sink=4.4, tail_first=True), dict(sink=4.3, m=t.LONG_MASS)):
        assert w.landing(**c)["stroke"] < w.STROKE, c


def test_the_forces_in_the_calculation_do_not_depend_on_the_time_step():
    a, b = w.landing(4.4), w.landing(4.4, dt=1e-5)
    assert b["wheel"] == pytest.approx(a["wheel"], rel=.02)


def test_the_steel_leg_and_every_bolt_stay_below_their_limit():
    for name, v in w.leg_stress().items():
        assert v[0] <= 1.0, name
    for name, v in w.small_parts().items():
        assert (v[0] if isinstance(v, tuple) else v) <= 1.0, name


def test_parked_with_the_new_wheel():
    r = w.rest()
    assert 10 < r["nose_up"] < 13
    assert r["up"] < 60                            # most of the travel is left for bumps
    assert r["nose_up"] == pytest.approx(w.TILT, abs=.3)


def test_folding_is_easy_by_hand_and_the_cable_always_pulls():
    p = w.pull()
    assert p["always_pulls"]
    assert p["hand"] < 80 and p["turns"] < 2.5


def test_it_falls_out_by_itself_below_70_knots():
    assert all(w.drop_out(v * .5144) > 1.25 for v in (0, 40, 60, 70))
    assert w.drop_out(0) > w.drop_out(40)          # the wind works against it
    assert w.lock_closes() > 2                     # the spring closes the lock with twice the work it needs


def test_the_folded_wheel_fits_in_the_tail():
    assert np.allclose(w.turn(w.HUB, w.FOLD)[1], w.HUB_FOLDED_Z, atol=.5)
    link, leg = w.fold_path()
    assert math.degrees(link[-1] - link[0]) == pytest.approx(110, abs=2)
    assert math.degrees(leg.min()) > -.1           # opening the lock presses the wheel down by a hair first: that is what keeps it shut
    assert (np.diff(leg)[10:] > 0).all()           # then the leg only goes up


def test_the_weights_add_up():
    assert w.total_kg() - w.OLD_KG == pytest.approx(dict(t.TAIL)["Tail wheel with spring, damper, lock and a wheel that can turn"], abs=.06)
    assert t.FRAME_WELDED == pytest.approx(frame.result()["welded"], abs=.1)


def test_the_lock_pin_holds_the_wheel_straight():
    assert small("lock pin of the swivel, pushed sideways") < .6


def test_page_quotes_the_calculation():
    text, r, land = PAGE.read_text(), w.rest(), w.landing(t.HARD_SINK)
    leg = max(v[0] for v in w.leg_stress().values())
    for q in (f"weighs {w.total_kg():.1f} kg in all, {w.total_kg() - w.OLD_KG:.1f} kg more", f"| Nose-up angle when parked | {r['nose_up']:.1f} degrees |", f"| Wheel travel used when parked | {r['up']:.0f} mm |",
              f"| Steel leg, hardest worked tube | {100 * leg:.0f} % of its limit |", f"| Fork | {100 * small('fork'):.0f} % of its limit |", f"| Lock pin | {100 * small('lock pin of the swivel, pushed sideways'):.0f} % of its limit |",
              f"| Wheel travel in a 5.5 m/s landing | {land['up']:.0f} mm |", f"| Highest force on the wheel in that landing | {land['wheel'] / 1000:.1f} kN |", f"| Highest force on the damper | {land['damper'] / 1000:.1f} kN |",
              f"**B3 stays at {t.BASE_EMPTY:.0f} kg empty.**"):
        assert q in text, q


def test_the_lamp_page_quotes_the_fastest_speed_to_lock():
    assert w.drop_out(w.fastest_to_lock()) >= 1 > w.drop_out(w.fastest_to_lock() + 1)
    assert f"above about {w.fastest_to_lock() / .5144:.0f} knots" in PAGE.read_text().lower()

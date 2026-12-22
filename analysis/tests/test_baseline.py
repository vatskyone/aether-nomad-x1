"""Balance, flotation, pitch and cabin checks of baseline B1."""
import math

import numpy as np
import pytest

from concept import baseline as b

FLYING = [n for n in b.LOADINGS if not n.startswith("parked")]


def test_full_seats_and_full_tank_fit_under_the_take_off_mass():
    m, _, _ = b.centre_of_mass(*b.LOADINGS["two people, bags, full fuel"])
    assert m <= b.MTOW + 1


@pytest.mark.parametrize("name", FLYING)
def test_stable_in_flight(name):
    _, x, _ = b.centre_of_mass(*b.LOADINGS[name])
    assert 0.05 < b.static_margin(x) < 0.30


@pytest.mark.parametrize("name", list(b.LOADINGS))
def test_does_not_sit_on_its_tail(name):
    _, x, z = b.centre_of_mass(*b.LOADINGS[name])
    assert math.degrees(math.atan((b.MAIN_X - x) / (z - b.GROUND_Z))) > 8


@pytest.mark.parametrize("name", FLYING)
def test_centre_of_mass_is_ahead_of_the_step(name):
    assert b.centre_of_mass(*b.LOADINGS[name])[1] < b.STEP_X


def test_floats_at_its_own_weight():
    for load in b.LOADINGS.values():
        m, x, _ = b.centre_of_mass(*load)
        d, t = b.float_level(m, x)
        v, xb, _, _ = b.immersed(d, t)
        assert v * 1000 == pytest.approx(m, rel=0.005) and xb == pytest.approx(x, abs=0.01)
        assert d < b.SILL_Z - 0.3


def test_side_floats_are_what_keeps_it_upright():
    m, x, z = b.centre_of_mass()
    assert all(b.righting_arm(m, x, z, h) > 0 for h in (2, 5, 10, 15, 20))
    assert b.righting_arm(m, x, z, 5, sponsons=False) < 0


def test_any_two_neighbouring_compartments_may_flood():
    for name, case in b.flood_cases().items():
        if name.startswith("without"):
            assert case["sill_above_water"] < 0.10          # why the last bulkhead is there
        else:
            three = name == "whole cabin and rear hull front part"
            assert case["floats"] and case["sill_above_water"] > (0.10 if three else 0.15), name


def test_trapped_water_in_the_tail_is_a_balance_hazard():
    """Why the tail bay is filled with foam, has a drain and a sensor, and is checked before every flight."""
    w = b.trapped_water(60)
    assert w["margin_dry"] > 0.05 and w["margin_wet"] < 0.03
    assert b.tail_volume() * (1 - b.FOAM_SHARE) < 0.16      # what is left for water once the foam is in


def test_wheels_stay_clear_of_the_propeller_and_the_road_width():
    inner = b.TRACK / 2 - b.MAIN_TYRE[1] / 2
    assert inner > b.PROP_D / 2                                     # stones thrown straight back pass beside the propeller
    assert 2 * b.SPONSON["y1"] <= 2.55
    top = np.interp(b.PROP_X, b.ROOF[:, 0], b.ROOF[:, 1])
    assert b.PROP_Z - b.PROP_D / 2 - top > 0.08                     # propeller tip to tail boom


def test_wheel_arm_reaches_all_three_positions():
    for x, z in (b.WHEEL_DOWN, b.WHEEL_KEEL, b.WHEEL_UP):
        assert math.dist(b.ARM_HINGE, (x, z)) == pytest.approx(b.ARM)
    assert b.WHEEL_KEEL[1] - b.MAIN_TYRE[0] / 2 == pytest.approx(0)  # tyre level with the keel
    assert b.WHEEL_UP[1] - b.MAIN_TYRE[0] / 2 > 0.35                 # folded: about level with the float sole


def test_nose_can_be_raised_against_the_high_thrust_line():
    _, x, z = b.centre_of_mass()
    assert b.pitch_checks(x, z)["rotation_speed_ratio"] < 0.8


def test_two_people_can_lie_down():
    c = b.cabin_space()
    assert c["length"] >= 1.95 and c["width_shoulders"] >= 1.10 and c["width_feet"] >= 0.75
    assert c["feet_x"] < b.BULKHEADS[-1]

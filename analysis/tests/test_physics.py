"""Checks against textbook values and against physical common sense."""
import math

import pytest

from concept import baseline as b
from concept.core import (G, KT, naca_planing, RHO0, Hull, Propeller, isa_density, landing, planing_resistance, rolling_friction, stall_speed, takeoff, thrust)
from concept.benchmarks import C172S
from concept.wheels import hole_drop, travel


def test_standard_atmosphere():
    assert isa_density(0) == pytest.approx(1.225, abs=0.001)
    assert isa_density(2440) == pytest.approx(0.963, abs=0.003)
    assert isa_density(0, 20) < isa_density(0)


def test_static_thrust_matches_momentum_theory():
    prop = Propeller(1.83, True, 1.0)
    p = 100e3 * 0.72
    assert thrust(100e3, 0.0, RHO0, prop) == pytest.approx((2 * RHO0 * prop.area * p * p) ** (1 / 3), rel=1e-6)


def test_thrust_falls_with_speed_and_never_beats_power():
    prop = Propeller(1.83)
    values = [thrust(119e3, v, RHO0, prop) for v in range(0, 60, 5)]
    assert values == sorted(values, reverse=True)
    assert all(t * v < 119e3 for t, v in zip(values, range(0, 60, 5)))


def test_stall_speed_scales_with_square_root_of_mass():
    ac = b.AIRCRAFT
    assert stall_speed(ac, 2.3, 900) / stall_speed(ac, 2.3, 450) == pytest.approx(math.sqrt(2))
    assert stall_speed(ac, ac.cl_ld) / KT == pytest.approx(39.3, abs=0.5)


def test_planing_resistance_is_a_plausible_share_of_load():
    for v in (10, 15, 20):
        assert 0.10 < planing_resistance(5000, v, Hull(1.2)) / 5000 < 0.30


def test_worse_surfaces_need_longer_runs():
    ac = b.AIRCRAFT
    runs = [takeoff(ac, s)["run"] for s in ("paved", "short grass", "long grass", "soft sand")]
    assert runs == sorted(runs)
    assert takeoff(ac, h=1500, d_temp=20)["run"] > takeoff(ac)["run"]
    assert takeoff(ac, headwind=5)["run"] < takeoff(ac)["run"]
    assert takeoff(ac, assist=lambda v, t: 1000)["run"] < takeoff(ac)["run"]


def test_big_soft_tyres_help_only_where_the_ground_gives_way():
    small, big = (0.50, 0.20), (0.66, 0.25)
    assert rolling_friction("paved", big) == rolling_friction("paved", small)
    assert rolling_friction("soft sand", big) < 0.75 * rolling_friction("soft sand", small)
    assert rolling_friction("soft sand", big, 1200) > rolling_friction("soft sand", big, 900)


def test_harder_landings_need_more_wheel_travel():
    assert travel(3.5, 0.10) > travel(2.5, 0.10) > 0
    assert travel(3.5, 0.05) > travel(3.5, 0.10)
    assert hole_drop(0.50) > hole_drop(0.66)


def test_braking_distance_matches_the_cessna_handbook():
    assert landing(C172S, "paved")["run"] == pytest.approx(175, rel=0.05)      # handbook ground roll
    assert landing(C172S)["run"] > 1.3 * landing(C172S, "paved")["run"]        # wet or long grass is worse still


def test_measured_flying_boat_hulls():
    """Load over resistance read from NACA TN 576, figure 19: low and high of the PB-1, NC and S-40 hulls."""
    hull = Hull(1.2, 20)
    for cv, cd, lo, hi in ((3.5, 0.4, 5.4, 5.7), (4.5, 0.2, 4.45, 4.9), (6.0, 0.1, 2.2, 2.5), (6.0, 0.2, 3.2, 3.8)):
        load = cd * 1000 * G * 1.2**3
        assert 0.93 * lo < load / naca_planing(load, cv * (G * 1.2) ** 0.5, hull) < 1.07 * hi


def test_reverse_thrust_matters_most_on_ice():
    ac = b.AIRCRAFT
    saved = lambda mu: landing(ac, mu_brake=mu)["run"] - landing(ac, mu_brake=mu, reverse_n=1200)["run"]
    assert saved(0.06) > 4 * saved(0.30)

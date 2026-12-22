"""The blade-element propeller is an independent check on the simple thrust formula used for sizing."""
import numpy as np
import pytest

from concept import baseline as b
from concept.core import RHO0, takeoff, thrust
from concept.propeller import CRUISE, TAKEOFF, best_blade, constant_speed


@pytest.fixture(scope="module")
def three_blades():
    return best_blade(1.78, 3)


def test_efficiency_stays_below_the_momentum_limit(three_blades):
    blade, r = three_blades
    v, rho, p = CRUISE["v"], CRUISE["rho"], CRUISE["p_w"]
    t = r["eta_cruise"] * p / v
    w = -v / 2 + np.sqrt(v * v / 4 + t / (2 * rho * np.pi * 1.78**2 / 4))
    assert 0.75 < r["eta_cruise"] < v / (v + w)
    ideal = (2 * RHO0 * np.pi * 1.78**2 / 4 * TAKEOFF["p_w"] ** 2) ** (1 / 3)
    assert 0.6 * ideal < r["static"] < ideal


def test_diameter_matters_more_than_blade_count():
    low, high = best_blade(1.78, 2)[1], best_blade(1.78, 8)[1]
    small, large = best_blade(1.60, 3)[1], best_blade(2.20, 3)[1]
    for key in ("liftoff", "eta_cruise"):
        assert large[key] - small[key] > 2 * (high[key] - low[key]) > 0


def test_take_off_run_agrees_with_blade_element_thrust(three_blades):
    blade, _ = three_blades
    speeds = np.arange(0.0, 32.0, 4.0)
    ac = b.AIRCRAFT
    detailed = [ac.prop.install * constant_speed(blade, v=v, **TAKEOFF) for v in speeds]
    simple = [thrust(TAKEOFF["p_w"], v, RHO0, ac.prop) for v in speeds]
    correction = lambda v, t: float(np.interp(v, speeds, np.subtract(detailed, simple)))
    for surface in ("short grass", "water"):
        assert takeoff(ac, surface, assist=correction)["run"] == pytest.approx(takeoff(ac, surface)["run"], rel=0.10)

"""Engine on its rubbers, frame, blade and wires: checked against NASA, by hand, and against the page that quotes the numbers."""
import math
from pathlib import Path

import numpy as np
import pytest

from concept import vibration as v

PAGE = (Path(__file__).parents[2] / "docs" / "vibration.md").read_text()


@pytest.fixture(scope="module")
def study():
    return v.study()


def test_against_nasa(study):
    """The second set of rubbers was not used to fit the places of the mounts."""
    off = [abs(b / a - 1) for a, b in study["nasa"]["AA"]]
    assert max(off) < 0.14 and np.mean(off) < 0.07
    assert max(abs(b / a - 1) for a, b in study["nasa"]["R1"]) < 0.01


def test_sag_by_hand():
    """Straight rubbers, engine weight ahead of them: down by weight over stiffness, plus the tilt."""
    m, e = v.OLD, v.ENGINE
    w, arm = 9.81 * e["kg"], 0.945 - e["at"][0]
    turn = w * arm / (4 * m["ka"] * 0.100**2)
    assert v.sag(m)["down"] == pytest.approx(1000 * (w / (4 * m["kr"]) + turn * (0.945 - v.SHAFT[0])), rel=0.02)


def test_wire_and_tube_by_hand():
    assert v.wire(1.0, 0.004, 7850 * math.pi / 4 * 0.004**2 * 100**2) == pytest.approx(50.0)
    assert v.hum(1.0, 0.02, ends=1.0) == pytest.approx(math.pi / 2 * math.sqrt(205e9 / 7850) * 0.02 / 4)


def test_plain_blade_matches_the_textbook(monkeypatch):
    """A bar of one section, clamped at one end: 0.56 / L^2 sqrt(EI / m)."""
    monkeypatch.setattr(v, "BLADE", ((0, 100, 20), (1000, 100, 20)))
    area, i = math.pi / 4 * 0.1 * 0.02, math.pi / 64 * 0.1 * 0.02**3
    monkeypatch.setattr(v, "BLADE_KG", 600 * area)
    assert v.blade(0, 10e9)[0] == pytest.approx(0.5596 * math.sqrt(10e9 * i / (600 * area)), rel=0.01)
    assert v.blade(2700, 10e9)[0] > 45, "turning at 45 per second has to stiffen it above that speed"


def test_new_rubbers_do_their_job(study):
    assert study["rest"]["new"]["down"] < 10 < 30 < study["rest"]["old"]["down"]
    assert study["passed"][2400] < 0.03
    assert max(study["modes"]["new"]) < 2 * v.CRUISE[0] / 60 / 1.41, "the firing beat in cruise lies well above all movements of the engine"


def test_cruise_is_calm_and_the_ground_range_is_not(study):
    h = study["hours"]
    assert h[(2200, 2700)][0][0] > 100 * h[(1000, 1150)][0][0]
    assert h[(2200, 2700)][1][0] < 1, "without rubber"
    assert max(r["feel"]["seat"] for r in study["feel"]["new"] if 2200 <= r["rpm"] <= 2700) < 2.5


def test_tail_strut_and_wire_clear_of_cruise(study):
    p = {n: (one, two) for n, _, one, two in study["parts"]}
    assert v.CRUISE[0] < p["Tail strut, first drawing"][1] < v.CRUISE[1] < v.FULL < p["Tail strut"][1]
    wire = p["Tail wire, 4 mm, pulled with 1,400 N"]
    assert wire[0] > v.FULL and wire[1] < v.CRUISE[0]


def test_page(study):
    s = study
    r, g, p, k = s["rest"], s["pull"], s["power"], s["kick"]
    h = {b: f"{x[0][0]:,.0f}" for b, x in s["hours"].items()}
    hz = {n: x for n, x, _, _ in s["parts"]}
    first = s["meets"][2][0]
    for text in (f"| Propeller sags at rest | {r['old']['down']:.0f} mm | {r['new']['down']:.0f} mm |", f"4.2 G pull-up | {g['old']['down']:.0f} mm | {g['new']['down']:.0f} mm |",
                 f"at full power | {p['old']['pipe']:.0f} mm | {p['new']['pipe']:.0f} mm |", f"start or stop | {k['old']:.0f} mm | {k['new']:.0f} mm |", f"about {100 * s['passed'][2400]:.0f} % of the firing beat",
                 f"idle and taxi | {h[(780, 860)]} |", f"1,150 rpm | {h[(1000, 1150)]} |", f"1,750 rpm | {h[(1300, 1750)]} |", f"ground checks | {h[(1800, 2000)]} |", f"2,150 rpm | {h[(2050, 2150)]} |",
                 f"flying | {h[(2200, 2700)]} |", f"more than the {h[(2200, 2700)]} in", f"between {min(first)} and {max(first)} rpm", f"half | {hz['Front wing strut, each half beside the helper strut']:.0f} times",
                 f"half | {hz['Rear wing strut, each half']:.0f} |", f"first drawing | {hz['Tail strut, first drawing']:.0f} |", f"now | {hz['Tail strut']:.0f} |", f"hum at {v.wire(1.194, 0.004, 900):.0f},"):
        assert text in PAGE, text

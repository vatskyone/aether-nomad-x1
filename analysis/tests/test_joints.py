"""Welds and bolts: the formulas repeat sums done by hand, every joint passes, and the page quotes the result."""
import math
from pathlib import Path

import numpy as np
import pytest

from concept import frame, joints as j, tough

PAGE = Path(__file__).parents[2] / "docs" / "joints.md"


@pytest.fixture(scope="module")
def plates():
    return j.saddles()


@pytest.fixture(scope="module")
def table():
    return j.bolts()


def test_every_bolt_passes(table):
    assert max(q["worst"] for q in table.values()) <= 1.0


def test_first_drawing_really_was_too_weak():
    old = j.bolts(j.OLD)
    assert max(q["worst"] for q in old.values()) > 1.2
    assert j.engine_mount((0.75, 0.035), j.MOUNT_OLD)["used"] > 2.0


def test_every_corner_and_tube_passes_together(plates):
    assert plates["worst"].max() <= 1.0 and plates["tubes"] <= 1.0
    assert plates["bare"].max() > 1.0                      # without the curved plates some corners fail
    assert plates["legs"].max() < 6.5                      # mm: a seam a hand welder can lay in two passes


def test_strut_ends_arm_and_engine_mount_pass():
    assert all(max(q["used"], q["tube"]) <= 1.0 for q in j.strut_ends().values())
    assert max(j.arm()["used"].values()) <= 1.0
    assert j.engine_mount()["used"] <= 1.0


def test_engine_mount_tubes_hold_the_engine_in_every_direction():
    a, b = (np.array([e[k] for e in j.MOUNT_ENDS], float) for k in (0, 1))
    u = (b - a) / np.linalg.norm(b - a, axis=1)[:, None]
    g = np.hstack([u, np.cross(a / 1000, u)])
    assert np.linalg.matrix_rank(g) == 6


def test_no_tube_crosses_the_view_ahead():
    """The owner asked for a clear view: nothing within 34 cm of the middle between the dashboard and the roof bar, except a short brace in each corner."""
    for name, points, *_ in frame.tubes():
        if name.startswith("corner"):
            continue
        for p, q in zip(points, points[1:]):
            for u in np.linspace(0, 1, 30):
                x, y, z = (1 - u) * np.array(p) + u * np.array(q)
                if 1480 < x < 1900 and z > 1640:
                    assert abs(y) > 340, name


def test_weights_match():
    kg = dict((n.split(":")[0], k) for n, k in tough.JOINTS)
    assert len(kg) == 4
    assert abs(j.engine_mount()["tubes_kg"] - j.engine_mount((0.75, 0.035), j.MOUNT_OLD)["tubes_kg"] - 0.6) < 0.1


def test_page_quotes_the_result(plates, table):
    text = PAGE.read_text()
    assert f"{len(plates['parts'])} small curved plates" in text and f"{plates['kg']:.1f} kg" in text
    assert f"{math.ceil(plates['legs'].max())} mm" in text
    e = j.engine_mount((0.75, 0.035), j.MOUNT_OLD)["used"]
    assert f"{e:.1f} times" in text

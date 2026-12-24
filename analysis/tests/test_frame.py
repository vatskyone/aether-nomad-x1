"""The steel frame: the program repeats known sums, every tube passes, and the page quotes the result."""
import math
from pathlib import Path

import numpy as np
import pytest

from concept import frame, tough

PAGE = Path(__file__).parents[2] / "docs" / "steel-frame.md"


@pytest.fixture(scope="module")
def model():
    return frame.Model(frame.tubes())


@pytest.fixture(scope="module")
def loads(model):
    return frame.forces(model, frame.SIZES)


@pytest.fixture(scope="module")
def groups(model, loads):
    return frame.check(model, frame.SIZES, loads)


def test_every_case_is_in_balance(model, loads):
    names, f, _ = loads
    assert len(names) == 41
    push = f.reshape(model.n, 6, -1)
    assert np.abs(push[:, :3].sum(0)).max() < 1
    turn = push[:, 3:].sum(0) + np.cross(model.p[:, None], push[:, :3].transpose(0, 2, 1)).sum(0).T
    assert np.abs(turn).max() < 1


def test_section_and_long_column_against_the_textbook():
    s = frame.section(1.0, 0.049)
    d, w = 0.0254, 0.049 * 0.0254
    assert s["a"] == pytest.approx(math.pi * (d - w) * w, rel=1e-6)
    i = math.pi / 64 * (d**4 - (d - 2 * w) ** 4)
    assert s["z"] == pytest.approx(i / (d / 2), rel=1e-6)
    assert frame.push_limit(s, 2.0) == pytest.approx(frame.FIXITY * math.pi**2 * frame.E * i / 2.0**2 / s["a"], rel=0.01)


def test_every_tube_passes_with_a_size_one_can_buy(groups):
    assert set(groups) == {g for g, *_ in frame.tubes()}
    assert max(q["used"] for q in groups.values()) <= 1.0
    assert all(w in frame.STOCK[d] for d, w in frame.SIZES.values())
    assert all(frame.SIZES[g][0] <= most for g, most in frame.ROOM.items())


def test_whole_frame_does_not_fold(model, loads):
    names, f, _ = loads
    pick = [names.index(n) for n in ("left wheel hits a rock", "hard landing on the left wheel", "pull-up, slow")]
    assert frame.shake(model, frame.SIZES, f[:, pick]).min() > 4.0


def test_weight_list_uses_this_frame(model):
    assert tough.FRAME_WELDED == pytest.approx(model.weight(frame.SIZES) * frame.MADE, abs=0.06)


def test_touch_down_speeds():
    limit = frame.leg_peak() * frame.M
    for mass, sink in ((tough.FULL, 4.4), (tough.LONG_MASS, 4.2)):
        assert tough.drop(sink, mass, **tough.GEAR_NEW)["peak"] * mass <= limit


def test_page_quotes_the_frame(model, groups):
    text, w = PAGE.read_text(), model.weight(frame.SIZES)
    for q in (f"| Tubes alone | {w:.1f} kg |", f"| With plates, lugs and weld metal | {w * frame.MADE:.1f} kg |", f"| {100 * max(g['used'] for g in groups.values()):.0f} % of its limit |",
              f"weighs {tough.BASE_EMPTY:.0f} kg empty", f"| B3 | {tough.FULL:.0f} kg | {tough.FULL_G:.1f} G | 4.4 m/s |", f"| B3 Plus | {tough.LONG_MASS:,.0f} kg | {tough.long_g():.1f} G | 4.2 m/s |"):
        assert q in text, q

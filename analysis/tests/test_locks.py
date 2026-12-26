"""Door pins, seat lock and aileron tabs: every part within its limit, and the page that quotes the numbers."""
from pathlib import Path

import pytest

from concept import locks as k

PAGE = (Path(__file__).parents[2] / "docs" / "locks.md").read_text()


@pytest.fixture(scope="module")
def study():
    return k.study()


def test_drawn_parts_hold(study):
    t = study["tab"]
    for name, shares in (("door", study["door"]), ("seat", study["seat"]), ("lean", study["lean"]), ("tab", {n: t[n] for n in ("bends", "horn", "wire", "skin")})):
        assert max(shares.values()) < 1, (name, shares)


def test_first_drawing_was_too_weak(study):
    assert study["door_old"]["bending"] > 1 and study["seat_old"]["pin"] > 4
    assert study["one_lock"]["pin"] > 1 and study["one_pin"]["insert"] > 1, "the page tells the pilot that both pins have to be in"


def test_tab_is_tight_and_stiff(study):
    assert study["play"] < 0.01 < study["play_old"]
    assert min(study["tab"]["hz"], study["tab"]["twist_hz"]) > 2 * study["tab"]["need_hz"]


def test_pin_by_hand():
    """90 kN mm on a 25 mm radius is 3.6 kN: single shear of an 8 mm pin at 517 MPa."""
    shear = 500 * 653 / 2 / 25 * 1.5 * 1.15 / (3.1416 * 16 * 517)
    assert k.seat()["pin"] >= shear


def test_page(study):
    s, pc = study, lambda x: f"{100 * x:.0f} %"
    for text in (f"| Door pin, bending | {pc(s['door_old']['bending'])} | {pc(s['door']['bending'])} |", f"the screws | not drawn | {pc(s['door']['insert'])} |",
                 f"| Seat lock, pin and plates | {pc(s['seat_old']['pin'])} | {pc(s['seat']['pin'])} |", f"hinge pins | {pc(s['seat_old']['pivot'])} | {pc(s['seat']['pivot'])} |",
                 f"side tubes | {pc(s['seat_old']['side'])} | {pc(s['seat']['side'])} |", f"horn | {pc(s['tab']['horn'])} | {pc(s['tab']['horn'])} |", f"rod | {pc(s['tab']['bends'])} | {pc(s['tab']['bends'])} |",
                 f"share of its depth | {pc(s['play_old'])} | {100 * s['play']:.1f} % |", f"tear out at {pc(s['one_pin']['insert'])}", f"500 N: {pc(s['one_lock']['pin'])}",
                 f"with {s['bags_g']:.1f} G", f"pull-up: {pc(s['lean']['side'])}", f"about {s['tab']['air']:.0f} N", f"about {round(s['tab']['twist_hz'], -1):.0f}", f"at least {s['spring']:.0f} N",
                 f"{round(4 * s['loads']['air'], -2):,.0f} N", f"{k.TAB['chord'] / 100:.1f} mm at the back edge", f"had {s['play_old'] * k.TAB['chord']:.0f} mm"):
        assert text in PAGE, text

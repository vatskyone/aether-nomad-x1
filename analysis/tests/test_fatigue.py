"""Wear from repeated load: the curves repeat their sources, the sums add up, and the page quotes the result."""
from pathlib import Path

import numpy as np
import pytest

from concept import fatigue as q, frame, joints, joints as j

PAGE = (Path(__file__).parents[2] / "docs" / "fatigue.md").read_text()


@pytest.fixture(scope="module")
def ev():
    return q.events()


@pytest.fixture(scope="module")
def study():
    return q.study()


def test_line_through_the_tests():
    """10 ksi up and down broke the tested tubes after 65,000 to 320,000 turns, 21 ksi after 14,000 to 26,000."""
    assert 65e3 < q.life(2 * 10 * q.KSI, "tube") < 320e3
    assert 14e3 < q.life(2 * 21 * q.KSI, "tube") < 26e3
    assert q.life(100, "tube", 0.71) < q.life(100, "tube")


def test_flat_seams_count_less_than_the_tests_showed():
    gain = np.exp(np.log(q.TAPERED).mean()) * 1000 / q.life(2 * 21 * q.KSI, "tube")
    assert 12 < gain < 16 and q.TAPER < gain / 3


def test_classes_meet_their_reference_points():
    assert q.life(100, "bolt") == pytest.approx(2e6 * q.MIDDLE)
    assert q.life(45, "wall") == pytest.approx(2e6 * q.MIDDLE)
    assert q.life(0.4, "wood") == pytest.approx(3e7) and q.life(1.0, "wood") == pytest.approx(1)
    assert q.life(2 * 19 * q.KSI, "aluminium") == pytest.approx(2000, rel=0.1)
    for kind in ("tube", "wall", "lug", "bolt", "aluminium"):
        n = q.life(np.linspace(5, 500, 400), kind)
        assert (np.diff(n) < 0).all() and np.abs(np.diff(np.log(n))).max() < 5


def test_unit_loads_add_up_to_the_cases_of_the_frame():
    """The hard landing of frame.py, put together from unit loads, gives the same stress."""
    a = q.answers(None)
    p = frame.leg_peak(3.2)
    mix = np.array([{"lift": 1, "right up": p, "left up": p, "right aft": 0.25 * p, "left aft": 0.25 * p}.get(u, 0) for u in a["units"]])
    names, load, info = frame.forces(a["model"], frame.SIZES)
    c = names.index("hard landing, wheels spin up")
    axial, _, _ = frame.solve(a["model"], frame.SIZES, load)
    area = frame.table(a["model"], frame.SIZES)["a"][:, 0]
    mine = (a["toe"] @ mix).mean(-1)[:, 0]                                     # around the tube the bending cancels
    assert np.allclose(mine, axial[:, c] / area / 1e6, atol=0.05)
    bolt = a["bolts"]["damper", 1] @ mix
    assert np.allclose(bolt, info[names[c]]["bolts"]["damper", 1], atol=1)


def test_events_match_the_life_curves(ev):
    count = lambda fam: sum(n for f, n, _ in ev if f == fam)
    assert count("landing") == pytest.approx(q.BOUNCE)
    assert count("rolling") == pytest.approx(460)
    assert count("gusts") > count("manoeuvres") > 1
    hardest = max(s for s, _ in q.bins(q.SINK, 0.3048 * q.HARDER))
    assert hardest == pytest.approx(3.2, abs=0.1)                              # one in 10,000 is the planned hard landing


def test_left_and_right_wear_the_same(ev):
    """Floor and roof have single diagonal tubes, and the engine turns one way, so the sides differ. Corners without such a tube have to be close."""
    q_ = q.answers(None)
    model = q_["model"]
    # whole tubes, not the pieces between their crossings
    uneven = {tuple(np.abs(p).round()) for g, path, *_ in frame.tubes() if "brace" in g and path[0][1] * path[-1][1] < 0 for p in (path[0], path[-1])}
    best = {}
    for r in q.frame_life(ev):
        if r["kind"] == "beside the seam":
            k = (r["tube"], tuple(np.abs(r["place"])), r["place"][1] > 0)
            best[k] = max(best.get(k, 0), r["wear"])
    seen = 0
    for (tube, place, side), w in best.items():
        if side and w > 1e-4 and (tube, place, False) in best:
            ratio = best[tube, place, False] / w
            limit = 1.6 if place in uneven else 1.22
            assert 1 / limit < ratio < limit, (tube, place, ratio)
            seen += 1
    assert seen > 40


def test_changes_help_and_bolts_are_not_the_problem(study):
    assert study["better"]["weakest"] > 4 * study["now"]["weakest"]
    assert study["better"]["first"]["middle"] > 2.5 * study["now"]["first"]["middle"]
    assert min(r["landings"] for r in study["bolts"] + study["struts"] + [study["wood"]]) > 1e6
    assert study["what_if"]["only rough ground"]["weakest"] < study["now"]["weakest"] < study["what_if"]["only smooth ground"]["weakest"]


def test_no_place_is_far_from_its_area():
    for r in q.frame_life():
        if 1 / max(r["wear"], 1e-12) < q.GOAL:
            p = np.array([r["place"][0], abs(r["place"][1]), r["place"][2]])
            assert min(np.linalg.norm(p - np.array(x)) for x in q.AREAS[q.area(r["place"])]) < 700


def test_the_page_quotes_the_result(study):
    hundred = lambda v: f"{round(v, -2):,.0f}"
    names = ["Wheel arms", "Lugs of the wheel arms", "Rear wing mount and roof", "Mount of the wheel damper", "Foot of the wing struts", "Front corners below the engine", "Tail and tail wheel mount",
             "Side of the baggage room", "Windscreen posts", "Leg of the tail wheel", "Engine mount"]
    for i, (name, (_, v)) in enumerate(zip(names, study["now"]["areas"].items()), 1):
        after = study["better"]["areas"][_]["landings"]
        row = next(l for l in PAGE.splitlines() if l.startswith(f"| {i} | {name}"))
        assert hundred(v["landings"]) in row and hundred(after) in row
    for k, label in (("as planned", "As planned"), ("only smooth ground", "Only smooth"), ("only rough ground", "Only rough"), ("landings 25 % harder", "Every landing 25")):
        assert hundred(study["what_if"][k]["weakest"]) in next(l for l in PAGE.splitlines() if l.startswith("| " + label))
    assert f"{study['better']['seams']} places" in PAGE
    assert f"slides {j.AXLE['collar'][-1][1] - j.AXLE['ends'][0]} mm deep" in PAGE and f"about {j.axle()['press']:.0f} N" in PAGE
    assert 250 <= study["better"]["first"]["middle"] / q.SAFE < 300 and "after 250 landings" in PAGE
    assert hundred(study["plus"]["weakest"]) == "8,800"


def test_shaking_from_the_engine_stays_small(study):
    assert study["shake"] < 5                                                  # MPa, only if the rubber mounts hold back nine tenths


def test_axle_holds_in_its_collar():
    """By hand: 9.4 kN at 166 mm and the side push at the ground bend it with 3.26 kNm; over 84 mm that is 72 N/mm2 at the edge."""
    a = j.axle()
    assert a["press"] == pytest.approx((4 * 9368 * 0.084 + 6 * 3260) / 0.084**2 / 0.04445 / 1e6, rel=0.02)
    assert max(a["press_used"], a["collar"], a["bolt"]) < 0.8


def test_arm_forces_balance():
    """The wheel arm hinge turns freely: no moment about its own axis at its ends."""
    tubes, part = joints.arm_ends()
    k = next(i for i, x in enumerate(tubes) if x[0] == "hinge tube" and round(x[1][1]) == 281)
    assert np.abs(part[k][3:6]).max() < 1


def test_the_page_counts_the_places():
    kinds = [r["kind"] for r in q.frame_life()]
    assert f"{kinds.count('beside the seam')} tube ends" in PAGE and f"at {kinds.count('wall of the carrying tube')} places" in PAGE

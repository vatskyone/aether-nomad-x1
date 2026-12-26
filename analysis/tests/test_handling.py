"""Handling and flutter: known answers, limits that the drawn aircraft must keep, and the page that quotes them."""
from pathlib import Path

import pytest

from concept import flutter as fl, handling as h, tough as t

PAGE = Path(__file__).parents[2] / "docs" / "handling.md"


@pytest.fixture(scope="module")
def study():
    return h.study()


def test_unsteady_air_has_its_two_known_ends():
    """Theodorsen: all of the steady lift when slow, half of it when fast."""
    assert abs(fl.lag(1e-6) - 1) < 0.01 and abs(fl.lag(100.0) - 0.5) < 0.01


def test_drawn_weight_is_the_planned_weight():
    kg = sum(i[0] for i in h.empty_items())
    assert kg == pytest.approx(t.BASE_EMPTY, abs=0.5)


def test_balance_in_every_loading(study):
    for loads in (study["loads"], study["plus"]):
        for x in loads.values():
            assert x["margin"] >= 0.05 and x["behind_wheels"] >= 16


def test_controls_are_enough(study):
    assert study["fin"]["now"]["plain"] >= 0.050
    assert all(x["used"] < 0.75 for x in study["landing"].values())
    assert study["roll"][45]["seconds"] < 5 and study["by_hand"][90]["seconds"] < 5
    assert max(v for k, v in study["strength"].items() if not k.endswith(("_n", "_mm"))) < 1


def test_tabs_make_rolls_lighter(study):
    t = study["tab"]
    assert t["strong"] < t["push"] < t["weak"] < t["plain"] and t["push"] / 9.81 < 40 and t["loss"] < 0.15
    assert study["by_hand"][90]["seconds"] < t["weak_by_hand"]["seconds"] < t["plain_by_hand"]["seconds"]


def test_no_shaking_below_the_design_speed(results):
    f = results["flutter"]
    assert min(f["wing"].values()) > f["dive"] and min(f["tail"].values()) > f["dive"]
    assert f["wing_no_weight"] < f["wing"]["as calculated"] and f["wing_open"] < f["wing"]["as calculated"]


def test_page_quotes_the_model(study, results):
    text, f = PAGE.read_text(), results["flutter"]
    a, b = f["wing"], f["wing_before"]
    m = lambda loads, k, s=1: (min(x[k] for x in loads.values()) * s, max(x[k] for x in loads.values()) * s)
    both = [*m(study["loads"], "behind_wheels"), *m(study["plus"], "behind_wheels")]
    used = m(study["landing"], "used", 100)
    for q in (f"| Wing with ailerons, as calculated | {b['as calculated']:.0f} kt | {a['as calculated']:.0f} kt |", f"about 30 kt | {min(a.values()):.0f} kt |",
              f"| Tail, as calculated | {f['before']:.0f} kt | {f['tail']['as calculated']:.0f} kt |", f"not run | {min(f['tail'].values()):.0f} kt |",
              f"up to {f['twist']['before']:.0f} kt only, the new one up to {f['twist']['now']:.0f} kt", f"come down to {f['wing_no_weight']:.0f} kt",
              *(f"| At {v} kt | {100 * study['left_before'][v]['all']:.0f} % | {100 * study['left'][v]['all']:.0f} % |" for v in (45, 90)),
              "loading | {:.1f} to {:.1f} % |".format(*m(study["loads"], "margin", 100)), "B3 Plus | {:.1f} to {:.1f} % |".format(*m(study["plus"], "margin", 100)),
              f"{min(both):.1f} to {max(both):.1f} degrees", f"{study['fin']['now']['plain']:.3f} | 0.050", f"about {study['fin']['now']['wind']['kt']:.0f} kt",
              f"at 45 kt | {study['roll'][45]['seconds']:.1f} s |", f"about {study['by_hand'][90]['seconds']:.1f} s instead of {study['tab']['plain_by_hand']['seconds']:.1f}", f"instead of {study['tab']['plain'] / 9.81:.0f}, somewhere between {study['tab']['strong'] / 9.81:.0f} and {study['tab']['weak'] / 9.81:.0f}", "flare | {:.0f} to {:.0f} %".format(*used), f"about {study['stick']['roll_90'] / 9.81:.0f} kg of push",
              f"scores about {min(x['factor'] for x in study['spin'].values()):.0f}"):
        assert q in text, q
    assert min(b.values()) < 40

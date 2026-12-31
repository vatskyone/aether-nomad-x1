"""The parts list of struts, wheel arms and engine mount uses the walls of the calculation, and the page quotes the weights."""
import csv
import math
from pathlib import Path

import pytest

from concept import joints, light

DOCS = Path(__file__).parents[2] / "docs"
DENSITY = {"4130": 7.85e-3, "6061-T6": 2.7e-3}      # g/mm3


@pytest.fixture(scope="module")
def rows():
    with open(DOCS / "data" / "b3-strut-arm-mount-tubes.csv", newline="") as f:
        return list(csv.DictReader(f))


def size(row):
    return float(row["outside_mm"]), float(row["wall_mm"])


def one(rows, part, piece):
    return next(r for r in rows if r["part"] == part and r["piece"].startswith(piece))


def test_walls_are_those_of_the_calculation(rows):
    for name, (outside, wall) in light.STRUTS.items():
        assert size(one(rows, "wing strut", f"{name} strut")) == pytest.approx((1000 * outside, 1000 * wall), abs=0.01)
    for name, key in (("main tube", "main tube"), ("shell", "sleeve"), ("brace", "brace"), ("hinge tube", "hinge tube")):
        assert size(one(rows, "wheel arm", name)) == pytest.approx([25.4 * v for v in joints.ARM[key]], abs=0.01)
    mount = [r for r in rows if r["part"] == "engine mount" and r["size_from"] == "calculation"]
    assert len(mount) == 12
    assert all(size(r) == pytest.approx([25.4 * v for v in joints.MOUNT], abs=0.01) for r in mount)


def test_no_tube_is_drawn_solid(rows):
    """The drawn weight of a tube is close to outside, wall and length. Ends cut to fit make it lighter, caps a little heavier."""
    for r in rows:
        if r["wall_mm"] == "-" or r["piece"].startswith("shell") or float(r["centre_length_mm"]) < 150:
            continue
        d, wall = size(r)
        whole = math.pi * (d - wall) * wall * float(r["centre_length_mm"]) * DENSITY[r["material"]]
        assert 0.75 * whole < float(r["weight_g_each_drawn"]) < 1.2 * whole, r["piece"]


def test_every_guessed_size_is_marked(rows):
    assert {r["size_from"] for r in rows} == {"calculation", "ASSUMPTION"}
    assert all(r["note"] for r in rows)


def test_audit_page_links_the_list():
    assert "data/b3-strut-arm-mount-tubes.csv" in (DOCS / "audit-b3.md").read_text()

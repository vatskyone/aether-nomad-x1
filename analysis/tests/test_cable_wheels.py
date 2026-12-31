"""Every wheel of the aileron cables is large enough, and the pages say what the lists say."""
import csv
from pathlib import Path

import pytest

from concept import handling, tough

DOCS = Path(__file__).parents[2] / "docs"
MINIMUM = 32.0      # mm in the groove. Own proposal in docs/audit-b3.md, not a rule: an engineer has to confirm it


@pytest.fixture(scope="module")
def wheels():
    with open(DOCS / "data" / "b3-aileron-cable-wheels.csv", newline="") as f:
        return list(csv.DictReader(f))


def test_every_wheel_meets_the_minimum(wheels):
    assert sum(int(r["wheels_per_aircraft"]) for r in wheels) == 19
    assert all(float(r["groove_mm"]) >= MINIMUM for r in wheels)


def test_new_wheels_keep_the_cable_inside_the_edge(wheels):
    new = [r for r in wheels if r["note"] == "new"]
    assert sum(int(r["wheels_per_aircraft"]) for r in new) == 10
    for r in new:
        assert float(r["size_before_mm"]) < MINIMUM
        assert float(r["edge_mm"]) >= float(r["groove_mm"]) + 2 * float(r["cable_mm"])


def test_weight_is_counted_the_same_way_in_both_places():
    wing_root = next(c[0] for c in handling.CHANGES if "wing root" in c[4])
    listed = next(kg for name, kg in tough.HANDLING if "cable wheels" in name)
    assert tough.b2.GROWTH * listed == pytest.approx(1.05 + wing_root, abs=0.01)


def test_audit_page_links_the_lists():
    page = (DOCS / "audit-b3.md").read_text()
    assert "data/b3-aileron-cable-wheels.csv" in page and "data/b3-wing-root-cable-parts.csv" in page

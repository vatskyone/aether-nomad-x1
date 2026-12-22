"""results.json must describe the code as it is now: run run_all.py after any change."""
import pytest

from concept import baseline as b
from concept.core import takeoff


def test_results_file_is_current(results):
    assert results["baseline"]["mtow"] == b.MTOW
    assert results["baseline"]["empty"] == pytest.approx(b.EMPTY, rel=1e-6)
    for s in ("short grass", "water"):
        assert results["baseline"]["takeoff"][s]["run"] == pytest.approx(takeoff(b.AIRCRAFT, s)["run"], rel=1e-6)


def test_targets_carry_a_probability(results):
    for key, u in results["uncertainty"].items():
        if isinstance(u, dict) and "must" in u:
            assert 0 <= u["chance_goal"] <= u["chance_must"] <= 1, key

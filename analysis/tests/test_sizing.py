from dataclasses import replace

import pytest

from concept.sizing import BY_KEY, Requirements, close, meets_field

REQ = Requirements()


@pytest.fixture(scope="module")
def hull():
    return close(BY_KEY["C"], REQ)


def test_mass_balance_closes(hull):
    assert hull["mtow"] == pytest.approx(hull["empty"] + REQ.payload + hull["fuel"], abs=1.5)


def test_requirements_are_met(hull):
    assert meets_field(hull["ac"], REQ, hull["mtow"])
    assert hull["land"]["run"] <= REQ.land_run * 1.001


def test_water_capability_is_not_free(hull):
    landplane = close(BY_KEY["A"], REQ)
    assert landplane["mtow"] < hull["mtow"] and landplane["l_100km"] < hull["l_100km"]


def test_more_payload_or_range_costs_mass(hull):
    assert close(BY_KEY["C"], replace(REQ, payload=REQ.payload + 40))["mtow"] > hull["mtow"] + 40
    assert close(BY_KEY["C"], replace(REQ, range_nm=550))["mtow"] > hull["mtow"]

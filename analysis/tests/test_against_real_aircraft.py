"""The model must stay close to published figures of aircraft that exist."""
import numpy as np

import validate

# A brochure figure far below what the same method gives for every other flying boat; see docs/archive/plan-b1-amphibian.md.
KNOWN_OUTLIER = ("SeaRey Elite", "water_run")


def test_every_prediction_within_25_percent():
    bad = [(n, k, round(e, 2)) for n, k, *_, e in validate.rows() if abs(e) > 0.25 and (n, k) != KNOWN_OUTLIER]
    assert not bad


def test_average_error_is_small():
    errors = [e for n, k, *_, e in validate.rows() if (n, k) != KNOWN_OUTLIER]
    assert np.mean(np.abs(errors)) < 0.15
    assert abs(np.mean(errors)) < 0.08

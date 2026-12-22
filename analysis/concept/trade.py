"""Scoring of the sized candidates: once with the dossier's priorities, once for a first-time private builder.

Efficiency and lifecycle cost come from the sizing model. The other scores are engineering judgement,
0 (worst) to 10 (best), with the reason beside each so that anyone can dispute and change them.
"""
from __future__ import annotations

import numpy as np

CRITERIA = ["efficiency", "lifecycle_cost", "safety", "simplicity", "repairability", "development_risk"]
WEIGHTS = np.array([0.20, 0.20, 0.20, 0.15, 0.10, 0.15])
DIY_WEIGHTS = np.array([0.10, 0.15, 0.25, 0.20, 0.10, 0.20])

# One private builder instead of an experienced team: (simplicity to build, development risk).
# B can use proven airframe plans or a kit plus bought floats; every other layout is an original design.
DIY = {"B": (8, 9), "C": (6, 5), "D": (6, 5), "E": (3, 2), "F": (3, 1), "G": (1, 0), "H": (1, 0), "I": (3, 3)}

JUDGEMENT = {  # key: (safety, simplicity, repairability, development risk, reason)
    "B": (6, 7, 8, 9, "Proven bolt-on floats; gear-down water landings flip it; propeller near spray"),
    "C": (7, 7, 8, 7, "Several types flying; lowest thrust line of the proven hulls; propeller behind occupants"),
    "D": (5, 7, 8, 7, "Proven, but twice the thrust-line height: strong pitch change on power loss, engine above cabin"),
    "E": (6, 4, 6, 4, "Long shaft adds a torsional-vibration and bearing problem; few flying examples"),
    "F": (5, 5, 6, 3, "Foils are exposed to debris; one type flew and its maker was liquidated"),
    "G": (6, 2, 4, 1, "Demonstrated in 1967 on a Lake LA-4; inflatable trunk and fan system never reached service"),
    "H": (5, 2, 3, 1, "Batteries, generator, four drives; STOL depends on power staying on"),
    "I": (7, 4, 7, 5, "Second engine helps in cruise but adds asymmetric-thrust risk at STOL speeds"),
}


def score_table(sized: dict, diy: bool = False) -> dict:
    """sized: key -> result of sizing.close(). The landplane A fails the water gate and is not scored."""
    keys = [k for k in sized if k in JUDGEMENT]
    fuel = {k: sized[k]["l_100km"] for k in keys}
    # purchase and upkeep scale with empty mass and power for a given level of technology
    cost = {k: sized[k]["empty"] / 600 + sized[k]["power"] / 110 + 0.5 * fuel[k] / 13 for k in keys}
    out = {}
    for k in keys:
        s, si, rp, dv, _ = JUDGEMENT[k]
        si, dv = DIY[k] if diy else (si, dv)
        out[k] = np.array([10 * min(fuel.values()) / fuel[k], 10 * min(cost.values()) / cost[k], s, si, rp, dv])
    return out


def ranking_robustness(scores: dict, weights=None, n: int = 20000, judgement_sd: float = 1.0, seed: int = 1) -> dict:
    """Share of random weightings and score errors for which each candidate comes first.

    weights: centre of the random weightings; every criterion counts the same if left out."""
    rng = np.random.default_rng(seed)
    keys = list(scores)
    base = np.array([scores[k] for k in keys])
    w = rng.dirichlet((np.ones(len(CRITERIA)) / len(CRITERIA) if weights is None else weights) * 12.0, n)
    noise = rng.normal(0, 1, (n, *base.shape)) * np.array([0.7, 0.7, *[judgement_sd] * 4])
    total = np.einsum("nkc,nc->nk", np.clip(base + noise, 0, 10), w)
    first = np.bincount(total.argmax(1), minlength=len(keys)) / n
    return dict(zip(keys, first))

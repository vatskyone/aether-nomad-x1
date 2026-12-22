"""The plan quotes the model. If the model changes, these tests say which sentence is out of date."""
from pathlib import Path

import pytest

DOCS = Path(__file__).parents[2] / "docs"


def quotes(r):
    b, u, k = r["baseline"], r["uncertainty"], r["ideas"]["kilo"]
    run, hot, cost = b["takeoff"], b["takeoff_hot_high"], r["build_cost"]
    wish = {w["change"]: w["mtow"] - r["reference"]["mtow"] for w in r["wish_price"]}
    aid = {a["name"]: a for a in r["ideas"]["takeoff_aids"]}
    five = lambda x: f"{5 * round(x / 5):.0f}"
    pc = lambda x: f"{100 * x:.0f} %"
    yield "PLAN.md", f"it weighs {b['mtow']:.0f} kg"
    for key, unit, digits in (("land_run", " m", 0), ("land_15m", " m", 0), ("water_run", " m", 0), ("climb", " m/s", 1),
                              ("l_100km", " L/100 km", 1), ("useful", " kg", 0), ("range_nm", " nm", 0)):
        v = u[key]
        yield "PLAN.md", f"| {v['p50']:.{digits}f}{unit} | {v['p10']:.{digits}f} to {v['p90']:.{digits}f} |"
    for key in ("useful", "range_nm", "l_100km"):
        yield "PLAN.md", f"{pc(u[key]['chance_must'])} / {pc(u[key]['chance_goal'])}"
    yield "PLAN.md", f"| **{b['empty']:.0f} kg** |"
    yield "PLAN.md", f"costs {k['nm_per_kg']:.0f} nm of range"
    yield "PLAN.md", f"{k['mtow_per_payload_kg']:.1f} kg heavier"
    for name, cell in (("paved", "Paved runway | wheels"), ("short grass", "Short grass | wheels"), ("long grass", "Long grass | wheels"), ("gravel", "Gravel | wheels"),
                       ("firm sand", "Firm sand | wheels"), ("soft sand", "Soft sand | not planned"), ("water", "Calm water | hull"),
                       ("dry snow on hull", "Dry snow | hull on its shoe"), ("wet snow on hull", "Wet snow | hull on its shoe")):
        yield "PLAN.md", f"| {cell} | {five(run[name]['run'])} m |"
    yield "PLAN.md", f"to {five(hot['water']['run'])} m, and the grass run from {five(run['short grass']['run'])} to {five(hot['short grass']['run'])} m"
    for name, words in (("4 seats and 380 kg payload", "Four seats would add {} kg"), ("Grass run of 100 m instead of 150", "costs {} kg and half as much fuel again"),
                        ("Retractable wide skis beside the wheels", "They cost {} kg"), ("Side floats that retract, instead of fixed ones", "Retraction adds {} kg"),
                        ("Full hybrid: generator, battery, four propellers", "{} kg heavier and"), ("Sliding shoe under the hull", "does the job for {} kg")):
        yield "PLAN.md", words.format(f"{wish[name]:.0f}")
    yield "PLAN.md", f"could save about {-wish['Wings with struts and fabric, instead of clean metal']:.0f} kg"
    yield "PLAN.md", f"first in {pc(r['trade']['dossier_weights']['C']['first_place_share'])} of cases"
    yield "PLAN.md", f"first in {pc(r['trade']['first_time_builder']['B']['first_place_share'])} of cases"
    yield "PLAN.md", f"likely about USD {1000 * round(cost['likely'] / 1000):,.0f}"
    own = {c["hours"]: c["total"] for c in r["cost"] if c["case"] == "Self-built"}
    yield "PLAN.md", f"about USD {own[100]:.0f} per hour"
    yield "PLAN.md", f"it is about {own[50]:.0f}."
    yield "PLAN.md", f"to about {five(aid['100 kg less on board']['grass'])} m, and a 10-knot headwind to {five(aid['10 kt headwind']['grass'])} m"
    yield "PLAN.md", f"model** of {r['workshop']['quarter_scale']['mass']:.1f} kg"
    for v in ("80", "90", "100", "110"):
        yield "PLAN.md", f"{b['cruise'][v]['l_100km']:.1f} "


def test_plan_quotes_the_model(results):
    missing = [f"{name}: {text!r}" for name, text in quotes(results) if text not in (DOCS / name).read_text()]
    assert not missing, "\n".join(missing)


@pytest.mark.parametrize("path", sorted(p.relative_to(DOCS).as_posix() for p in DOCS.rglob("*.md")))
def test_local_links_exist(path):
    import re
    file = DOCS / path
    for target in re.findall(r"\]\((?!https?:|#|<)([^)#\s]+)", file.read_text()):
        assert (file.parent / target).exists(), f"{path} links to {target}"

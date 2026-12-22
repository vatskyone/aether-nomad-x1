"""The plan quotes the model. If the model changes, these tests say which sentence is out of date."""
from pathlib import Path

import pytest

DOCS = Path(__file__).parents[2] / "docs"


def quotes(r):
    b, u, k = r["baseline"], r["uncertainty"], r["ideas"]["kilo"]
    run, hot, build = b["takeoff"], b["takeoff_hot_high"], r["build_cost"]
    ref, dry = r["reference"], r["candidates"]["A"]
    wish = {w["change"]: w for w in r["wish_price"]}
    kg = lambda name: f"{abs(wish[name]['mtow'] - ref['mtow']):.0f}"
    fuel = lambda name: f"{100 * (wish[name]['l_100km'] / ref['l_100km'] - 1):.0f} %"
    aid = {a["name"]: a for a in r["ideas"]["takeoff_aids"]}
    five = lambda x: f"{5 * round(x / 5):.0f}"
    pc = lambda x: f"{100 * x:.0f} %"
    say = lambda *texts: [("archive/plan-b1-amphibian.md", t) for t in texts]

    # section 1
    yield from say(f"Fully loaded it weighs {b['mtow']:.0f} kg", f"about {five((u['land_run']['p50'] + u['dirt_run']['p50']) / 2)} m on grass or a dirt track, {five(u['water_run']['p50'])} m on water and {five(u['soft_sand']['p50'])} m on soft sand",
                   f"about {b['cruise']['90']['l_100km']:.0f} litres of fuel per 100 km", f"about {10 * round(u['range_nm']['p50'] / 10):.0f} nautical miles")
    small = wish["Small wheels instead of big ones"]
    yield from say(f"make the aircraft {kg('Small wheels instead of big ones')} kg heavier and add {ref['l_100km'] - small['l_100km']:.1f} litres per 100 km",
                   f"weigh about {10 * round((ref['mtow'] - dry['mtow']) / 10):.0f} kg less and burn {pc(1 - dry['l_100km'] / ref['l_100km'])} less fuel")
    # section 2
    for key, unit, digits in (("land_run", " m", 0), ("dirt_run", " m", 0), ("soft_sand", " m", 0), ("land_15m", " m", 0), ("water_run", " m", 0),
                              ("climb", " m/s", 1), ("l_100km", " L/100 km", 1), ("useful", " kg", 0), ("range_nm", " nm", 0)):
        v = u[key]
        yield from say(f"| {v['p50']:.{digits}f}{unit} | {v['p10']:.{digits}f} to {v['p90']:.{digits}f} | {v['must']:g} | {v['goal']:g} | {pc(v['chance_must'])} / {pc(v['chance_goal'])} |")
    yield from say(f"in about {five(100 * u['all_musts'])} cases out of 100", f"raises those {five(100 * u['all_musts'])} cases to about {100 * r['levers']['50 kg lighter and that propeller']:.0f}",
                   f"| **{b['empty']:.0f} kg** |", f"B1 assumes {b['empty']:.0f} kg", f"costs {k['nm_per_kg']:.0f} nm of range", f"{k['mtow_per_payload_kg']:.1f} kg heavier",
                   "The model gives {:.1f} L/100 km at 80 kt, {:.1f} at 90, {:.1f} at 100 and {:.1f} at 110".format(*(b["cruise"][v]["l_100km"] for v in ("80", "90", "100", "110"))))
    # sections 3 and 4
    for name, cell in (("paved", "Paved runway | wheels"), ("short grass", "Short grass | wheels"), ("rough dirt track", "Rough dirt track | wheels"), ("gravel", "Gravel | wheels"),
                       ("long grass", "Long grass | wheels"), ("firm sand", "Firm sand | wheels"), ("soft wet ground", "Soft wet ground | wheels"), ("soft sand", "Soft sand | wheels"),
                       ("water", "Calm water | hull"), ("dry snow on hull", "Dry snow | hull and side supports"), ("wet snow on hull", "Wet snow | hull and side supports")):
        yield from say(f"| {cell} | {five(run[name]['run'])} m |")
    yield from say(f"to {five(hot['water']['run'])} m, and the grass run from {five(run['short grass']['run'])} to {five(hot['short grass']['run'])} m",
                   f"would lean {r['ideas']['snow']['lean_deg']['wing tip']:.0f} degrees and rest on a wing tip")
    two = min(v["sill_above_water"] for n, v in r["flooding"].items() if not n.startswith("floor not"))
    yield from say(f"the sill stays {100 * two:.0f} cm above calm water", f"the lowest door sill is {100 * r['flooding']['intact']['sill_above_water']:.0f} cm above calm water")
    # sections 5 to 7
    for w, row in (("owner_rugged", "Yours today"), ("first_time_builder", "A first-time builder's"), ("dossier_weights", "The first dossier's")):
        share = {x: r["trade"][w][x]["first_place_share"] for x in "CBD"}
        best = max(share, key=share.get)
        line = next(t for t in (DOCS / "archive/plan-b1-amphibian.md").read_text().splitlines() if t.startswith(f"| {row}"))
        yield "archive/plan-b1-amphibian.md", f"{line.split('|')[1].strip()} | " + " | ".join(f"**first in {pc(v)} of cases**" if x == best else pc(v) for x, v in share.items()) + " |"
    yield from say(f"Four seats would add {kg('4 seats and 380 kg payload')} kg", f"costs {kg('Grass run of 100 m instead of 150')} kg and almost half as much fuel again",
                   f"to about {five(aid['100 kg less on board']['grass'])} m, and a 10-knot headwind to about {five(aid['10 kt headwind']['grass'])} m",
                   f"save {kg('Clean metal wings without struts')} kg against clean metal ones", f"31-inch ones add another {kg('Even bigger wheels, 31 inch')} kg",
                   f"Price: {kg('Side floats that lower to become skis')} kg and {fuel('Side floats that lower to become skis')} more fuel, against "
                   f"{kg('Separate retractable skis beside the wheels')} kg and {fuel('Separate retractable skis beside the wheels')} for separate skis",
                   f"It adds {kg('Side floats that fold away in flight')} kg", f"{kg('Full hybrid: generator, battery, four propellers')} kg heavier and {fuel('Full hybrid: generator, battery, four propellers')} more fuel")
    # section 11
    new, used = (next(e for e in r["ideas"]["engine_budget"] if e["name"].startswith(n)) for n in ("New Rotax", "Used Lycoming O-360, used auto"))
    own = {(c["case"], c["hours"]): c["total"] for c in r["cost"]}
    yield from say(f"costs about USD {1000 * round(build['likely'] / 1000):,.0f}. A thrifty one costs about USD {1000 * round(build['thrifty'] / 1000):,.0f}", f"about {1000 * round(build['high'] / 1000):,.0f}",
                   f"about {used['saves']:,.0f} | {used['mass'] - new['mass']:.0f} kg more at take-off, {pc(used['lph'] / new['lph'] - 1)} more fuel, {five(used['water_hot'])} m instead of {five(new['water_hot'])} m on a hot mountain lake",
                   f"about USD {own['Self-built', 100]:.0f} per hour", f"it is about {own['Self-built', 50]:.0f}.", f"model** of {r['workshop']['quarter_scale']['mass']:.1f} kg")


def test_plan_quotes_the_model(results):
    missing = [f"{name}: {text!r}" for name, text in quotes(results) if text not in (DOCS / name).read_text()]
    assert not missing, "\n".join(missing)


@pytest.mark.parametrize("path", sorted(p.relative_to(DOCS).as_posix() for p in DOCS.rglob("*.md")))
def test_local_links_exist(path):
    import re
    file = DOCS / path
    for target in re.findall(r"\]\((?!https?:|#|<)([^)#\s]+)", file.read_text()):
        assert (file.parent / target).exists(), f"{path} links to {target}"

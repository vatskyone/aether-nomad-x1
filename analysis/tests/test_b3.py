"""Version B3: the page quotes the model, savings are counted once, and the simulator agrees with the calculation."""
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
PAGE = ROOT / "docs" / "version-b3.md"
ROWS = (("land_run", "Take-off run, short grass", " m", 0), ("soft_sand", "Take-off run, soft sand", " m", 0), ("land_15m", "Take-off over a 15 m obstacle, grass", " m", 0),
        ("high_run", "Take-off run on a hot mountain strip", " m", 0), ("climb", "Climb at sea level", " m/s", 1), ("fast_kt", "Normal cruise", " kt", 0),
        ("l_100km", "Fuel at 90 kt", " L/100 km", 1), ("useful", "Useful load", " kg", 0), ("range_nm", "Range with 180 kg of people and bags", " nm", 0))


def quotes(b):
    case = {c["name"]: c for c in b["cases"]}
    trio = [case[n] for n in ("B2", "B3 with a simple propeller", "B3")]
    for key, label, unit, d in ROWS:
        yield f"| {label} | " + " | ".join(f"{c[key]['p50']:.{d}f}{unit}" for c in trio) + f" | {trio[2][key]['must']:g} | {100 * trio[2][key]['chance_must']:.0f} % |"
    for name, c in case.items():
        yield f"| {name} | {c['empty']:.0f} kg | {c['mtow']:.0f} kg | {100 * c['all_musts']:.0f} |"
    yield f"smallest stability margin is {min(x['static_margin_pct'] for x in b['balance'].values()):.0f} %"
    for x in b["mass"]:
        yield f"| {x['item']} | {x['kg']:+.0f} kg |"
    for x in b["drag"]:
        yield f"| {x['item']} | {1000 * x['m2']:+.0f} |"
    yield f"falls from {b['f0_b2']:.2f} to {b['f0']:.2f} m²"
    s = b["stability"]
    yield f"Cessna 172 {s['cessna_172']:.3f}, B2 {s['b2']:.3f}, B3 {s['b3']:.3f}, B3 on floats {s['b3_floats']:.3f}"
    yield f"from {s['worst_margin_wheels_pct']:.1f} to {s['worst_margin_floats_pct']:.1f} %"


def test_page_quotes_b3(results):
    text = PAGE.read_text()
    assert not [q for q in quotes(results["b3"]) if q not in text]


def test_heavy_propeller_keeps_the_balance(results):
    for name, x in results["b3"]["balance"].items():
        assert x["static_margin_pct"] > 5 and x["behind_wheels_deg"] > 16, name


def test_weight_and_target(results):
    b = results["b3"]
    case = {c["name"]: c for c in b["cases"]}
    assert case["B3"]["all_musts"] >= 0.90 and case["B3"]["mtow"] <= 940
    assert case["B3 with a simple propeller"]["mtow"] == 900      # heavier, its hot mountain run is too long


def test_fin_is_large_enough(results):
    s = results["b3"]["stability"]
    assert s["b3"] > s["aim"] > s["b2"]


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node.js")
def test_simulator_agrees_with_the_model():
    names = ["land", "B2", "B3", "B3, simple propeller", "B3 Plus", "B3-X"]
    runs = [subprocess.Popen(["node", "test.js", n], cwd=ROOT / "simulator", stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for n in names]
    for n, r in zip(names, runs):
        out = r.communicate()[0]
        assert r.returncode == 0 and "ok " in out, n + "\n" + out

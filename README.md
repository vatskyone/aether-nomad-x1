# Portage

A plan for a private, non-commercial, home-built bush plane: two seats, room to sleep, big soft wheels, and floats that bolt on later. Earlier files call it X1.

> **Concept only. Do not build from anything in this repository.** No drawing, size or number here has been checked by an aircraft engineer, tested or approved.

![Three-view sketch of version B2](docs/figures/b2-three-view.svg)

## Read in this order

1. **[The plan](docs/PLAN.md)**: the aircraft, the costs, the phases, the next steps. Then **[version B3](docs/version-b3.md)**, the current design with its [interior](docs/interior.md), [landing gear, controls and turbo kit](docs/landing-controls-turbo.md) and [lighter wing parts](docs/lighter-b3.md), the studies of its [handling](docs/handling.md), [engine cooling](docs/cooling.md), [small locks](docs/locks.md) and [shaking](docs/vibration.md), and the proposed **[B3 Plus](docs/version-b3-plus.md)**, compared with a Bearhawk Patrol. Newest: **[stronger B3 and long-range B3 Plus](docs/stronger-b3.md)**. B3 is the base model, B3 Plus the long-range one. The **[steel frame](docs/steel-frame.md)** is now calculated, and the [tail wheel](docs/tail-wheel.md) has its own spring, damper and locks. **[Wear from many landings](docs/fatigue.md)** shows which seams should be checked first. **[The big check of B3](docs/audit-b3.md)** lists what was wrong in the drawing, what holds every part, and what is still open. B3 on floats: **[B3-S](docs/version-b3s.md)**.
2. **[Your ideas, tested one by one](docs/founder-ideas.md)** (on the earlier amphibian): big wheels and suspension, side skis, sealed hull, engine, propeller, boosters, batteries.
3. **[Building X1 for less](docs/cheaper-build.md)** (on the earlier amphibian): engines, materials, prices.
4. **[Phase 1 guide](docs/guides/phase-1.md)**: the cabin mock-up, test pieces and models, step by step.
5. **[Decisions](docs/registers/decisions.md)**, **[requirements](docs/registers/requirements.md)**, **[risks](docs/registers/risks.md)** and **[assumptions](docs/registers/assumptions.csv)**.
6. **Research:** [existing aircraft](docs/research/market-and-precedents.md), [engines and parts](docs/research/propulsion-and-components.md), [rules by country](docs/research/regulatory-paths.md), [lessons from four short-field aircraft](docs/research/short-takeoff-aircraft.md), [what others built from ideas like yours](docs/research/founder-ideas-precedents.md). [All other sources](docs/references.md).
7. **Archive:** the [amphibian plan B1](docs/archive/plan-b1-amphibian.md) and its [limits](docs/archive/requirements-b1.md).

## The model behind the numbers

The folder [`analysis/`](analysis) holds a small Python model. It calculates thrust, drag, take-off and landing on each surface, weight, balance, floating, cost and uncertainty. It needs Python 3.11 or newer.

Install the two packages it uses:

```bash
pip install numpy pytest
```

Recalculate every number and chart (about five minutes):

```bash
cd analysis && python3 run_all.py
```

Check it against real aircraft and against the text of the plan:

```bash
cd analysis && python3 -m pytest -q tests
```

| To change | Edit |
|---|---|
| what the aircraft must do | `Requirements` in `analysis/concept/sizing.py` |
| the current aircraft, B3 | `analysis/concept/b3.py` |
| version B2, which it starts from | `analysis/concept/land.py` |
| the archived amphibian, B1 | `analysis/concept/baseline.py` |
| engines | `analysis/concept/benchmarks.py` |
| prices | `analysis/concept/cost.py` |

If a number changes, the tests name the sentences in the plan that are out of date.

## The flight simulator

Open `simulator/index.html` in a browser. Choose one of two maps in the menu, each a real place of 20 by 20 miles. Fly by day or night, in the weather you choose.

**British Columbia**, in the Coast Mountains: 13 strips, one of them beside a village at 1,930 m, and two lakes for the float version B3-S. The heights, lakes, rivers, forest, farms and colours come from satellites (Copernicus DEM GLO-30, Copernicus Sentinel-2, ESA WorldCover 2021). The strips, the village, the lake cabins and the life in the water are invented.

**Moab, Utah**: 20 by 20 miles around 38.6305 N, 109.5977 W, with the town, the Colorado River, the well-known arches and Canyonlands Field, the real airport. 13 runways and strips and two stretches of river for B3-S. Canyonlands Field and Sky Ranch are real, the other landing places are invented. Heights come from the USGS 3D Elevation Program, with laser surveys drawn every 4 m, colours and plant cover from Copernicus Sentinel-2 and ESA WorldCover 2021, and buildings, roads, bridges and power lines from Overture Maps (© OpenStreetMap contributors, Microsoft, Esri, Google and others, ODbL). The trees and small plants are drawn for this map by `make_desert_trees.py` and `make_desert_plants.py`: the kinds are those of the region, each single plant is invented. The arches are modelled from published sizes. `make_moab.py` builds the map data.

The ground and sky photos, and the scanned plants of British Columbia, come from [Poly Haven](https://polyhaven.com) and are public domain (CC0). It uses the model's figures for every version. Its tests are `node simulator/test.js`, `node simulator/test-water.js` and `node simulator/test-land.js`. Not for flight training.

## How to work on it

- A decision is written in the decision log before the design changes.
- Every figure is called an estimate until it has been measured.
- Personal data, supplier quotes and anything you may want to protect stay out of this public repository.

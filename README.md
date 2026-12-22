# X1

A plan for a private, non-commercial, home-built aircraft: two seats, room to sleep behind them, and the ability to use land and water without adding parts.

> **Concept only. Do not build from anything in this repository.** No drawing, size or number here has been checked by an aircraft engineer, tested or approved.

![Three-view sketch of baseline B1](docs/figures/baseline-three-view.svg)

## Read in this order

1. **[The plan](docs/PLAN.md)**: the answer, the aircraft, the costs, the phases, the first 90 days.
2. **[Your ideas, tested one by one](docs/founder-ideas.md)**: big wheels and suspension, side skis, sealed hull, engine, propeller, boosters, batteries.
3. **[Building X1 for less](docs/cheaper-build.md)**: engines, materials, prices.
4. **[Phase 1 guide](docs/guides/phase-1.md)**: the cabin mock-up, test pieces and models, step by step.
5. **[Decisions](docs/registers/decisions.md)**, **[requirements](docs/registers/requirements.md)**, **[risks](docs/registers/risks.md)** and **[assumptions](docs/registers/assumptions.csv)**.
6. **Research:** [existing aircraft](docs/research/market-and-precedents.md), [engines and parts](docs/research/propulsion-and-components.md), [rules by country](docs/research/regulatory-paths.md), [lessons from four short-field aircraft](docs/research/short-takeoff-aircraft.md), [what others built from ideas like yours](docs/research/founder-ideas-precedents.md). [All other sources](docs/references.md).

## The model behind the numbers

The folder [`analysis/`](analysis) holds a small Python model. It calculates thrust, drag, take-off and landing on each surface, weight, balance, floating, cost and uncertainty. It needs Python 3.11 or newer.

Install the two packages it uses:

```bash
pip install numpy pytest
```

Recalculate every number and chart (about half a minute):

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
| shape, balance, compartments | `analysis/concept/baseline.py` |
| engines | `analysis/concept/benchmarks.py` |
| prices | `analysis/concept/cost.py` |

If a number changes, the tests name the sentences in the plan that are out of date.

## How to work on it

- A decision is written in the decision log before the design changes.
- Every figure is called an estimate until it has been measured.
- Personal data, supplier quotes and anything you may want to protect stay out of this public repository.

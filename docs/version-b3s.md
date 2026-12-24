# Version B3-S

Portage, version B3-S (S for sea), 24 December 2026. **First study, with a 3D model of the float kit. Nothing here is built or tested.** It is [B3](version-b3.md) on two floats that come off again: the same aircraft, not a second one. All figures are estimates from `analysis/concept/b3s.py`. An aircraft engineer and a float builder have to redo them before anyone builds it.

## The floats

- Two straight floats, 4.9 m long, 0.65 m wide and 893 litres each. Together they carry 1.9 times the full weight.
- The shape is a float that NACA tested in a water tank for light seaplanes ([TN 716](https://ntrs.nasa.gov/citations/19930081485), [TN 1524](https://ntrs.nasa.gov/citations/19930082208)). My method comes within 5 % of the two take-off examples in the second report.
- Six closed compartments in each. With one full of water it should lean less than 4 degrees. With two neighbours full it still floats in four of five cases. **The two just behind the step are the exception, so that wall needs care.**
- The propeller stays 0.55 m above calm water.
- The floats fix to the aircraft at four points and stay one unit on a trolley. Goal: swap with the wheels in under two hours, with two people and a hoist. That is my own guess. [Normal floats take about four hours](https://planeandpilotmag.com/water-stinson/).

## What it costs in performance

| At 940 kg | On wheels | On floats |
|---|---|---|
| Empty weight | 636 kg | 679 kg |
| People, bags and fuel | 304 kg | 261 kg |
| Fast cruise | 112 kt | 107 kt (101 to 114) |
| Range, two people and 40 kg of bags | 525 nm | 400 nm (359 to 449) |
| Climb at sea level | 5.6 m/s | 5.4 m/s |

| Take-off from calm water, no wind | Run | Over 15 m |
|---|---|---|
| Full weight, sea level | 174 m | 293 m |
| The same, with a third more water drag | 252 m | 370 m |
| 800 kg, sea level | 102 m | 202 m |
| Full weight, lake at 1,500 m | 343 m | 493 m |
| Full weight, lake at 1,500 m, 20 °C warmer | 556 m | 730 m |
| 800 kg, lake at 1,500 m, 20 °C warmer | 240 m | 370 m |

Landing takes about 132 m on the water, or 379 m from a height of 15 m. The air drag of the floats is the weakest number: real floatplanes lose more speed than such sums say, so I plan with nearly twice the calculated drag.

## Balance

- Floats make the aircraft less steady up and down. With all bags behind the seats the margin falls to 4.4 %. With 20 kg of them in lockers in the floats it is 6.9 %, so the lockers are part of the plan.
- They also make the nose wander. A small fin under the tail (0.10 m²) is meant to bring that back.

## Open questions

1. **The steel frame needs a proper calculation first.** Floats seem to add only about 5 kg of tubes near the rear points. But the same rough sum suggests that the frame of the base model is too thin around the dampers for a hard landing on wheels. It leaves out panels and gussets, so it is probably too strict, but it has to be checked.
2. Real drag of floats, struts and wires.
3. The wall behind the step.
4. Salt water: what has to be stainless, painted or rinsed.
5. In the United States, expect [at least 5 hours of new test flights](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_90-89C.pdf).

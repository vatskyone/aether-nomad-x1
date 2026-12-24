# Version B3-S

Portage, version B3-S (S for sea), 24 December 2026. **First study, with a 3D model of the float kit, and flyable in the simulator. Nothing here is built or tested.** It is [B3](version-b3.md) on two floats that come off again: the same aircraft, not a second one. All figures are estimates from `analysis/concept/b3s.py`. An aircraft engineer and a float builder have to redo them before anyone builds it.

## The floats

- Two straight floats, 4.9 m long, 0.65 m wide and 893 litres each. Together they carry 1.8 times the full weight.
- The shape is a float that NACA tested in a water tank for light seaplanes ([TN 716](https://ntrs.nasa.gov/citations/19930081485), [TN 1524](https://ntrs.nasa.gov/citations/19930082208)). My method comes within 5 % of the two take-off examples in the second report.
- Six closed compartments in each. With one full of water it should lean less than 4 degrees. With two neighbours full it still floats in four of five cases. **The two just behind the step are the exception, so that wall needs care.**
- The propeller stays 0.55 m above calm water.
- The floats fix to the aircraft at four points and stay one unit on a trolley. Goal: swap with the wheels in under two hours, with two people and a hoist. That is my own guess. [Normal floats take about four hours](https://planeandpilotmag.com/water-stinson/).

## What it costs in performance

| At 970 kg | On wheels | On floats |
|---|---|---|
| Empty weight | 661 kg | 690 kg |
| People, bags and fuel | 309 kg | 280 kg |
| Fast cruise | 112 kt | 107 kt (101 to 114) |
| Range, two people and 40 kg of bags | 519 nm | 467 nm (420 to 524) |
| Climb at sea level | 5.4 m/s | 5.1 m/s |

| Take-off from calm water, no wind | Run | Over 15 m |
|---|---|---|
| Full weight, sea level | 196 m | 319 m |
| The same, with a third more water drag | 298 m | 421 m |
| 800 kg, sea level | 102 m | 202 m |
| Full weight, lake at 1,500 m | 402 m | 561 m |
| Full weight, lake at 1,500 m, 20 °C warmer | 718 m | 905 m |
| 800 kg, lake at 1,500 m, 20 °C warmer | 240 m | 370 m |

Landing takes about 136 m on the water, or 384 m from a height of 15 m. The air drag of the floats is the weakest number: real floatplanes lose more speed than such sums say, so I plan with nearly twice the calculated drag.

## Balance

- Floats make the aircraft less steady up and down. With all bags behind the seats the margin falls to 5.2 %. With 20 kg of them in lockers in the floats it is 7.6 %, so the lockers are part of the plan.
- They also make the nose wander. A small fin under the tail (0.10 m²) is meant to bring that back.

## Test flights in the simulator

A test pilot in the code flew B3-S from flat water. The simulator works out lift, drag and slamming on 11 slices of each float, so it is a second look at the numbers above, but not an independent one.

| Take-off run on calm water, full weight | Plan | Simulator |
|---|---|---|
| Sea level | 196 m | 196 m |
| Lake at 1,500 m | 402 m | 399 m |
| Lake at 1,500 m, 20 °C warmer | 718 m | 587 m |

Both use the same tank measurements for the water drag. In the third case they disagree. Trust the longer figure.

- **On the two lakes of the simulator, at 700 m,** it lifts off after about 300 m and stops within about 100 m.

- **Hard touch-downs:** at up to 3 m/s and between 3 degrees nose down and 8 degrees nose up the floats held and the aircraft stayed upright, on calm water.
- **Side wind:** landings went well up to 8 m/s (16 kt) straight from the side. At 10 m/s a wing tip touched the water.
- **Full power and full pedal together lean it far over.** Turn with little power.

The water has waves from the wind, a wake, foam and spray, and the lakes are now up to 40 m deep in the middle. The depths are invented.

## Open questions

1. **An engineer has to check the [new steel frame](steel-frame.md).** It now carries the float loads without extra tubes.
2. Real drag of floats, struts and wires.
3. The wall behind the step.
4. Salt water: what has to be stainless, painted or rinsed.
5. In the United States, expect [at least 5 hours of new test flights](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_90-89C.pdf).

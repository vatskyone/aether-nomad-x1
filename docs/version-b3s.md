# Version B3-S

Portage, version B3-S (S for sea), 24 December 2026. **First study, with a 3D model of the float kit, and flyable in the simulator. Nothing here is built or tested.** It is [B3](version-b3.md) on two floats that come off again: the same aircraft, not a second one. All figures are estimates from `analysis/concept/b3s.py`. An aircraft engineer and a float builder have to redo them before anyone builds it.

## The floats

- Two straight floats, 4.9 m long, 0.65 m wide and 893 litres each. Together they carry 1.8 times the full weight.
- The shape is a float that NACA tested in a water tank for light seaplanes ([TN 716](https://ntrs.nasa.gov/citations/19930081485), [TN 1524](https://ntrs.nasa.gov/citations/19930082208)). My method comes within 5 % of the two take-off examples in the second report.
- Six closed compartments in each. With one full of water it should lean less than 4 degrees. With two neighbours full it still floats in four of five cases. **The two just behind the step are the exception, so that wall needs care.**
- The propeller stays 0.55 m above calm water.
- The floats fix to the aircraft at four points and stay one unit on a trolley. Goal: swap with the wheels in under two hours, with two people and a hoist. That is my own guess. [Normal floats take about four hours](https://planeandpilotmag.com/water-stinson/).

## What it costs in performance

| At 980 kg | On wheels | On floats |
|---|---|---|
| Empty weight | 662 kg | 693 kg |
| People, bags and fuel | 318 kg | 287 kg |
| Fast cruise | 112 kt | 106 kt (101 to 113) |
| Range, two people and 40 kg of bags | 516 nm | 463 nm (417 to 519) |
| Climb at sea level | 5.3 m/s | 5.0 m/s |

| Take-off from calm water, no wind | Run | Over 15 m |
|---|---|---|
| Full weight, sea level | 193 m | 316 m |
| The same, with a third more water drag | 302 m | 425 m |
| 800 kg, sea level | 97 m | 195 m |
| Full weight, lake at 1,500 m | 397 m | 558 m |
| Full weight, lake at 1,500 m, 20 °C warmer | 695 m | 885 m |
| 800 kg, lake at 1,500 m, 20 °C warmer | 226 m | 355 m |

Landing takes about 131 m on the water, or 379 m from a height of 15 m. The air drag of the floats is the weakest number: real floatplanes lose more speed than such sums say, so I plan with nearly twice the calculated drag.

## Balance

- Floats make the aircraft less steady up and down. With all bags behind the seats the margin falls to 3.2 %, and 5 % is the least I accept. With 20 kg of them in lockers in the floats it is 5.6 %. **So on floats only 20 kg may lie behind the seats. The lockers are part of the plan.**
- They also make the nose wander. The first version of this page counted on a small fin of 0.10 m² under the tail. The [handling study](handling.md) used the tail as drawn, which is smaller than planned. Now about four times that is needed (0.36 m²): the fin under the tail and one small fin at each end of the tailplane, about 4 kg together. **All three are drawn now.** The side fins stand 96 cm from the middle, above the tail struts, because fins right at the tips would let the tail start to shake at 155 kt instead of 172. They come off with four screws each when the wheels go back on.

## Test flights in the simulator

A test pilot in the code flew B3-S from flat water. The simulator works out lift, drag and slamming on 11 slices of each float, so it is a second look at the numbers above, but not an independent one.

| Take-off run on calm water, full weight | Plan | Simulator |
|---|---|---|
| Sea level | 193 m | 229 m |
| Lake at 1,500 m | 397 m | 437 m |
| Lake at 1,500 m, 20 °C warmer | 695 m | 647 m |

Both use the same tank measurements for the water drag. They differ by up to 19 %. Trust the longer figure.

- **On the two lakes of the simulator, at 700 m,** it lifts off after about 300 m and stops within about 100 m.

- **Hard touch-downs:** at up to 3 m/s and between 3 degrees nose down and 8 degrees nose up the floats held and the aircraft stayed upright, on calm water.
- **Side wind, with gusts:** 40 of 40 landings went well up to 9 m/s (17 kt) straight from the side, if the pilot leans the aircraft into the wind. At 10 m/s a wing tip touched the water in 3 of 40. Without leaning into the wind it already happened in 12 of 40 landings at 8 m/s.
- **Full power and full pedal together lean it far over.** Turn with little power.

The water has waves from the wind, a wake, foam and spray. Streams carry the aircraft along. The lakes are up to 40 m deep in the middle. The depths, the plants and the animals are invented.

## Open questions

1. **An engineer has to check the [new steel frame](steel-frame.md).** It now carries the float loads without extra tubes.
2. Real drag of floats, struts and wires.
3. The wall behind the step.
4. Salt water: what has to be stainless, painted or rinsed.
5. In the United States, expect [at least 5 hours of new test flights](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_90-89C.pdf).

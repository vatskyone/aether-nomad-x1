# Engine cooling: does it stay cool in a slow climb?

Portage, 26 December 2026. **A first calculation, not a proof.** Every number is an *estimate* from `analysis/concept/cooling.py`, for the engine cover as it is drawn. Count on 15 °C more or less. An engineer has to check it, and only temperature gauges in a real engine will settle it.

## In short

- **The cover drawn before would have cooked the engine.** Its inner walls stopped 5 to 7 cm short of the cover, so most of the air would have gone past the cylinders instead of between their fins. No earlier check had looked at it.
- **It is redrawn:** larger openings in front, a closed air box with rubber strips, an opening for the oil cooler, and a flap under the engine that opens for climbs.
- **On a hot day, climb at 75 to 80 kt,** once the trees are behind you. A steep, slow climb at full power is only for a few minutes.
- The changes add about 0.4 kg.

## How it works

The engine is cooled by air. Air enters beside the propeller hub, fills the space above the cylinders, is pressed down between their fins, and leaves under the belly. What counts is the pressure between top and bottom, which engine builders measure in inches of water. Lycoming asks for [5.5 inches at full power](https://www.aopa.org/news-and-media/all-news/2006/june/pilot/airframe-and-powerplant-(4)) for this engine. Many small bush planes get less and live with it: a [Super Cub owner measured](https://www.supercub.org/forum/threads/cowling-inlet-ramps.62123/page-2) 3.2 inches and 241 °C at the cylinder heads.

The limit for the heads is [260 °C, and about 224 °C is kinder for long life](https://www.eaa.org/eaa/aircraft-building/builderresources/while-youre-building/building-articles/engines-and-firewalls/engine-cooling-tips). For oil it is [118 °C](https://generalaviationnews.com/2005/07/22/what-is-the-maximum-oil-temp-for-this-engine).

The formulas for the air flow and the head temperature come from [NASA report CR-3405](https://ntrs.nasa.gov/citations/19810013485), which measured an engine of this kind, and from [NASA tunnel tests](https://ntrs.nasa.gov/citations/19980214918) of openings. For the numbers of the Super Cub above, the formula gives 239 °C. The owner read 241.

## Climb at full power, flap open

| | Pressure | Hottest head | Oil |
|---|---|---|---|
| Best climb, 68 kt, 15 °C day | 2.6 in | 244 °C | 76 °C |
| Best climb, 68 kt, 38 °C day | 2.4 in | 259 °C | 98 °C |
| **At 80 kt, 38 °C day** | 3.1 in | **249 °C** | 91 °C |
| Steep climb, 59 kt, 38 °C day | 2.0 in | 269 °C | 104 °C |
| From a strip at 2,000 m, 22 °C | 2.0 in | 248 °C | 79 °C |
| B3 Plus at full weight, 38 °C day | 2.5 in | 259 °C | 98 °C |
| On floats, 65 kt, 38 °C day | 2.3 in | 262 °C | 100 °C |

- **Climbing at 80 kt costs little:** the climb falls from 4.5 to 4.3 m/s on a hot day.
- **The steep climb passes the limit after about 4 minutes** if the heads start at 200 °C. That is enough to clear trees.
- With the first cover the same formula gives far more than 350 °C. It was not made for such cases, so read that as "much too hot", not as a number.

## What if a guess is wrong

At 80 kt on a 38 °C day, hottest head:

| | |
|---|---|
| As planned | 249 °C |
| Propeller blows less air in than I think | 252 °C |
| Rubber strips worn | 252 °C |
| Flap forgotten shut | 260 °C |
| Nine tenths of the power | 241 °C |

## Cruise and ground

- **Cruise at 107 kt with the flap shut:** 222 °C, or 239 °C when it is 20 °C warmer than normal. With the flap open it would be 227 °C then. At 90 kt it is 207 °C.
- **The flap saves drag.** Shut, the cooling air costs about 0.019 m² of drag area, open 0.035. The [performance figures](stronger-b3.md) already count 0.048, so I leave them as they are.
- **In cold weather the oil may stay too cool,** below 82 °C, and then water does not boil out of it. A plate in front of the oil cooler is the usual cure.
- **On the ground,** taxiing is no problem. Full power without moving reaches the limit in about 3 minutes, so keep run-ups short and point the nose into the wind.

## What is drawn

| | Before | Now |
|---|---|---|
| Free opening in front | about 230 cm², the starter ring covers the rest | about 500 cm² |
| Walls around the cylinders | end 5 to 7 cm below the cover, open in the middle | closed box, 2 cm below the cover, rubber strip in the gap |
| Oil cooler | behind a wall without a hole | own opening above the last left cylinder |
| Air exit | 482 cm², fixed | 482 cm² shut, about 850 open |

**The flap opens by itself if its wire breaks,** because the air pushes it open. The knob is grey-blue, left of the throttle: push to climb, pull to cruise.

## Before anyone relies on it

1. One temperature gauge on each cylinder and one for the oil, with a warning at 246 °C.
2. Look for light between rubber strips and cover, with a lamp inside.
3. Measure the pressure above and below the cylinders in the first flights, on a cool day.
4. Then hot-day climbs in steps, ready to lower the nose.

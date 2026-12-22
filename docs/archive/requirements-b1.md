# Requirements register

> **Archived.** These were the limits for the amphibian B1. Current list: [requirements](../registers/requirements.md).

Version 3, 22 December 2026, for baseline B1. This is the list the aircraft is judged against. Change a line here first, then the design.

- **Must**: without it the aircraft does not do its job, or is not safe. **Should**: aimed for; a goal that may be traded. **Could**: later. **Won't**: ruled out for the first aircraft.
- All performance is at full weight, sea level, standard air, no wind, unless stated.
- "Estimate" comes from the model. Nothing is verified yet.
- One person builds this aircraft, so that person owns every line.

## What it is for

| ID | Requirement | Level | Why | How it will be checked | Now |
|---|---|---|---|---|---|
| R-01 | Carry two people of 90 kg and 40 kg of bags | Must | The mission. Replace with real weights in week 1. | Weighing | Estimate: yes |
| R-02 | Flat space for two to sleep, at least 1.95 m long and 1.10 m wide at the shoulders | Must | Camping anywhere, no tent | Two people sleep in the mock-up | 1.95 × 1.14 m on paper |
| R-03 | Use paved runways, grass, dirt tracks, gravel, sand, calm water and prepared or known snow with no part added or swapped | Must | The core idea | Flight tests, one surface at a time | Snow and ice unproven |
| R-04 | Range of 300 nm with R-01 on board and 45 minutes of reserve; goal 400 nm | Must / Should | A useful trip without fuel at the destination | Measured fuel burn | **266 nm, too short**; 81 if heavy and draggy |
| R-05 | Take off outer wings and tailplane to fit 2.55 m of width, by two people, in 45 minutes | Should | Trailer at home instead of a hangar | Timed trial | 2.52 m on paper |
| R-06 | When toughness and looks or speed conflict, toughness wins | Must | Owner's rule | Design reviews | Applied in B1 |

## Rough ground and snow

| ID | Requirement | Level | Why | How it will be checked | Now |
|---|---|---|---|---|---|
| R-07 | Roll at take-off speed over a 0.30 m wide hole and a 75 mm step without damage | Must | Dirt tracks and wild strips | Wheel arm on a test rig, then taxi tests | Not calculated yet beyond tyre drop of 4 cm |
| R-08 | Touch down at 3.2 m/s with at most three times the normal load on each main wheel | Must | Short, rough landings by an average pilot | Drop test of one wheel arm | 0.22 m of travel on paper |
| R-09 | Main tyres press on the ground with at most 80 kPa | Must | Soft ground | Weighing, tyre print on paper | 70 kPa |
| R-09a | At least 0.30 m under the belly and 1.0 m under the propeller, wheels down, fully loaded | Must | Stones, grass, ruts | Measuring | 0.36 m and 1.37 m |
| R-09b | Stands and slides level on hard snow and ice, no wing touching | Must | The belly alone leans 17 degrees | Model on a table, sled test | Wheels held at keel height |
| R-09c | Wheels fold and unfold with mud, sand and ice in the wheel arches | Must | Jammed wheels end trips, or worse | 200 cycles on the rig, dirty and salted | Not started |

## Performance

| ID | Requirement | Must | Goal | Why | How it will be checked | Estimate |
|---|---|---|---|---|---|---|
| R-10 | Stall speed with landing flap, no more than | 45 kt | 38 kt | Energy in a bad landing grows with speed squared | Flight test | 39 kt |
| R-11 | Take-off run on short grass and on a rough dirt track, no more than | 200 m | 150 m | Leaves half of a 400 m strip as margin | Measured runs | 188 m, 192 m |
| R-11a | Take-off run on soft sand, no more than | 300 m | 250 m | Beaches, dry river beds | Measured runs | **308 m, too long** |
| R-12 | Take-off over a 15 m obstacle, grass, no more than | 330 m | 280 m | Trees | Measured runs | **340 m, too long** |
| R-12a | Landing from 15 m on grass, no more than | 450 m | 400 m | Landing needs more room than take-off | Measured runs | 417 m |
| R-13 | Take-off run on calm water, no more than | 300 m | 250 m | Small lakes | Measured runs | 267 m |
| R-14 | Climb at full weight, at least | 3.0 m/s | 4.0 m/s | Getting out of valleys, reserve for a tired engine | Flight test | 3.1 m/s |
| R-15 | Fuel at 90 kt, no more than | 15 L/100 km | 13 L/100 km | Running cost. Relaxed from 14 and 12 when ruggedness became the first priority. | Measured burn | 14.1 L/100 km |
| R-16 | Useful load, at least | 280 kg | 310 kg | R-01 plus fuel for 300 nm (400 nm) | Weighing | 289 kg |
| R-17 | Finished empty weight, no more than | 700 kg | 670 kg | Follows from R-16 at 980 kg | Weighing | 677 kg, and at least 50 kg less wanted |
| R-18 | Structure sized for | 990 kg | | Limit of the largest suitable parachute found | Engineer's report | Used in the mass estimate |

## Safety

| ID | Requirement | Level | Why | How it will be checked |
|---|---|---|---|---|
| R-20 | Strength for at least 3.8 times the full weight upward and 1.5 downward, for gusts (a first estimate reaches 4.7 upward when light and 2.7 downward), and for hard water landings. Safety factor 1.5, more for composites. The engineer sets the final values. | Must | A big wing on a light aircraft feels gusts strongly | Engineer's report, static load test |
| R-21 | Spare buoyancy of at least 80 % | Must | European code | Calculation and flooding test. Estimate: over 300 % |
| R-22 | Floats, upright, with any one compartment flooded; goal: any two neighbours | Must / Should | Hulls get holed far from help. One compartment was the older US rule for this size. | Flooding test of the model and the aircraft. Estimate: any two, cabin included, with the sill 19 cm above the water, if the cabin floor is watertight |
| R-22a | No opening in the main hull below the waterline at rest, except drain plugs | Must | The best seal is no hole | Drawing check |
| R-22b | Less than 1 litre of water inside after 24 hours afloat | Must | Balance, corrosion, weight | Leak test of each compartment with air and soapy water, then a day afloat |
| R-22c | Every compartment has a drain plug, a high vent and a water sensor, and can be checked and emptied in 5 minutes | Must | 60 litres in the tail would remove all stability with a light pilot alone | Timed trial |
| R-23 | Positive stability in every permitted loading, at least 5 % margin | Must | Controllable by an ordinary pilot | Calculation, model, flight test. Estimate: 7 to 25 %; the engine-off and hands-off cases are still to be checked |
| R-24 | Stall gives a warning at least 5 kt before it happens and drops a wing by less than 15 degrees | Must | Loss of control kills most | Model, then flight test |
| R-25 | Full power on or off can be held with one hand at every speed | Must | The high engine changes the pitch balance | Model, then flight test |
| R-26 | The pilot is warned before landing with the wheels wrong for the surface | Must | The classic amphibian accident | Bench, taxi and flight test |
| R-27 | The aircraft stays upright after a wheels-down landing on calm water | Should | Warnings get missed | Repeated model landings |
| R-28 | Two exits on opposite sides, each usable in 10 seconds, under water and upside down | Must | Drowning in the cabin | Mock-up, then a pool trial with a trained team |
| R-29 | Whole-aircraft parachute rated above the real take-off weight | Must | Engine failure over water, forest or mountains | Supplier's letter, engineer's check of the attachments |
| R-30 | The engine keeps running after any single electrical failure | Must | The chosen engine needs electricity | Switch-off test on the ground |
| R-31 | Carbon monoxide and fuel-vapour alarms, always powered | Must | People sleep above the tank and near the engine | Test gas |
| R-32 | Nothing in front of the propeller can come loose: every part is fastened twice | Must | Rear propellers eat loose parts | Inspection |
| R-33 | No software is needed to fly, and none can move a control | Must | Simple failures, simple checking | Design review |

## Building and owning

| ID | Requirement | Level | Why | How it will be checked |
|---|---|---|---|---|
| R-40 | Every structural method has been used by amateurs at this size | Must | One builder, no factory | Named example for each |
| R-41 | Runs on road petrol with up to 10 % ethanol, or avgas | Must | Fuel in remote places, cost | Engine manual, tank soak test |
| R-42 | Wheels, brakes, belts, filters and keel shoe replaceable with hand tools | Must | Repairs away from home | Trial |
| R-43 | Fresh-water rinse points at engine, radiator and wheel wells; no bare steel below the floor | Must | Salt | Inspection after a year |
| R-44 | Fits the simplest amateur-built rules of the chosen country | Must | Permission to fly | Authority's written answer |
| R-45 | Side floats with a flat, smooth sole and strong points, ready to become lowering skis | Should | Second stage without cutting the aircraft open | Drawing check |
| R-46 | Engine mount and structure accept both the Rotax 916 iS and the Lycoming O-360 | Should | Saves up to USD 39,000 and keeps the choice open | Drawing check, balance calculation for both |
| R-47 | Every expensive choice has a cheaper version with its price in weight and performance written down | Should | Cost-efficient build | [Cheaper build](../cheaper-build.md) |

## Won't, for the first aircraft

Four seats. Rockets, jets or nitrous. Electric boosters. Separate retractable skis. Swappable landing gear. Autopilot or AI in control. Night flying, flight in cloud or in icing. Rough water, breaking waves and unknown snow. Sale to others.

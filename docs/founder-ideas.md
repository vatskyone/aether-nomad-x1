# Your ideas, tested one by one

22 December 2026. Every idea was put on the same aircraft, baseline B0 (920 kg, 160 hp), and calculated with the same model. Numbers are estimates.

Two kinds of cost appear here:

- **Bolted on:** the idea is added to B0 as it is. The aircraft gets heavier and performs less well elsewhere.
- **Resized:** the whole aircraft grows until it does its full job again. This is the honest price, and it is always higher.

## Summary

| Idea | Verdict | Block |
|---|---|---|
| 1. Efficient propeller, or our own | Buy a proven one. Make your own for the scale model. | First aircraft |
| 2. The best engine | Rotax 916 iS, unmodified | First aircraft |
| 3. Retractable wide skis | Replace by a sliding shoe under the hull | First aircraft: shoe. Skis: not planned. |
| 4a. Belly that floats | Yes, this is the design | First aircraft |
| 4b. Retractable side floats | Keep them, but fixed | First aircraft |
| 5. Jets, rockets, nitrous | No. Two electric boosters do the same job better. | Later, if tests show a need |
| 6. Two seats and room to sleep | Yes | First aircraft |
| 7. Lithium batteries | Helper and short emergency power, never the main energy | Later, with idea 5 |
| 8. Hybrid engine | Mild version: same as 5 and 7. Full version: no. | Later |

**Block 1 is the first aircraft: simple, and it must fly.** Block 2 is what you may add once it has proved itself. Block 1 only leaves room for Block 2: strong points in the wing, an empty cable duct, and a battery place in the bow.

## 1. A very efficient propeller, like on big military aircraft

**The instinct is right: the propeller matters a lot.** The lesson from the big transports is different from what it looks like, though.

A propeller is efficient when it moves a lot of air gently, so a large diameter helps most. The A400M has eight curved blades because it must absorb about 368 kW for each square metre of propeller circle, at much higher speed. X1 has 47 kW per square metre. We designed the best blade for each case and compared them:

![More blades hardly help, more diameter does](figures/propeller-choice.svg)

| Change, against three blades of 1.78 m | Cruise efficiency | Thrust at lift-off |
|---|---|---|
| Eight blades instead of three | +0.7 % | +2 % |
| 2.05 m instead of 1.78 m | +3 % | +7 % |
| 2.2 m instead of 1.78 m | +4 % | +10 % |

**What to do**

- Buy a three-blade propeller with automatic pitch and, if possible, reverse. Reverse shortens the stop on ice from about 310 m to 125 m and lets the aircraft back away from a dock.
- 1.78 m is the largest suitable rear propeller we found in catalogues. A larger one needs a taller mount, so it is a question for version B1.
- **Do not make the one you fly behind.** A failed blade can tear the engine off its mount.
- **Do make one for the quarter-scale model.** The tool in `analysis/concept/propeller.py` designs the blade: 0.445 m across. It is a good way to learn.

## 2. The best engine for the money and the fuel

We sized the whole aircraft around each engine, for 300 nm with two people and bags. An engine that is stronger but heavier makes everything else heavier too.

| Engine | Take-off weight | Grass run | Water run | Water run, hot mountain lake | Climb | Fuel at 90 kt |
|---|---|---|---|---|---|---|
| Rotax 912 iS, 100 hp | 790 kg | 194 m | 267 m | 649 m | 3.2 m/s | 16.3 L/h |
| Rotax 914, 115 hp | 809 kg | 176 m | 228 m | 322 m | 3.2 m/s | 18.1 L/h |
| Rotax 915 iS, 141 hp | 857 kg | 155 m | 189 m | 262 m | 4.7 m/s | 19.6 L/h |
| **Rotax 916 iS, 160 hp** | **852 kg** | **140 m** | **165 m** | **227 m** | **4.7 m/s** | **18.8 L/h** |
| UL Power 520i, 170 hp | 892 kg | 137 m | 161 m | 306 m | 5.3 m/s | 20.8 L/h |
| Lycoming O-360, 180 hp | 958 kg | 142 m | 169 m | 325 m | 5.8 m/s | 23.0 L/h |
| Continental CD-155 diesel | 960 kg | 164 m | 206 m | 287 m | 4.3 m/s | 15.3 L/h |

- **Rotax 916 iS is the first choice.** Its turbocharger keeps full power on a hot mountain lake, where engines without one lose the most.
- **Rotax 912 iS is the frugal choice.** It is cheaper, lighter and burns 13 % less, but it needs long lakes near sea level.
- **UL Power 520i is the reserve.** It is simpler and probably cheaper. Nobody seems to have cooled one behind a cabin yet.
- **The diesel burns least** but weighs about 65 kg more, which eats the gain on trips of normal length.
- **Leave the engine as the factory made it.** Boosting it ends the warranty and adds risk where you can least afford it.

Prices, safety notices and details are in the [engine study](research/propulsion-and-components.md). Buy the engine only at Gate 3: the final weight decides which one is right.

## 3. Retractable wide skis for sand, snow and ice

**The belly is already the widest ski on the aircraft.** The bottom of the hull offers about 2.9 m². A pair of skis would offer about 1 m².

| | Pressure on the ground |
|---|---|
| Hull, about 2.9 m² | 3 kPa |
| Skis, about 1 m² | 9 kPa |
| Tyres | about 140 kPa |

In settled snow that carries 5 kPa, the hull sinks about 14 cm before the snow holds it. In firm snow, about 7 cm.

**Skis that retract next to retracting wheels are heavy.** They add about 42 kg themselves. Once the aircraft is resized, that becomes 134 kg and 18 % more fuel. They also give each leg two jobs, two positions and more ways to fail. On Burt Rutan's SkiGull, which had exactly this kind of ski, one was damaged on the first landing. It was later changed to larger wheels that work separately from the skis.

**What to do: a sliding shoe.** This is a replaceable strip of tough plastic or metal along the keel, wide enough to protect the hull. It weighs about 8 kg, or 24 kg after resizing.

- **Snow:** land on the hull and shoe with the wheels up. Test on a sled first, because sticking and getting moving again are the real problems.
- **Ice:** the ground is hard, so wheels work. Stopping is the problem, and reverse solves most of it.
- **Sand:** skis do not help, because sand drags. Large soft tyres do, on firm sand only.

## 4. Retractable floats and a belly that floats

**The floating belly: yes.** Loaded to 920 kg the aircraft sits 39 cm deep. The hull could hold up about four times that weight before water reached the door sill; the rules ask for 1.8 times. If any two neighbouring compartments flood, cabin included, it still floats.

**Retractable side floats: no, for three reasons.**

1. **They would cost more than they save.** Folding gear for two floats weighs about 20 kg. After resizing the aircraft is 52 kg heavier, and it uses 2 % *more* fuel although the drag is lower.
2. **They are needed at rest.** Without them the hull rolls over by itself, even at 2 degrees of tilt. A float that failed to come down would turn a calm landing into a capsize.
3. **Fixed ones do other work:** a step into the cabin, a base for wing struts, and a place for foam.

The Taylor Coot reaches the same result with thick wing roots that touch the water, and no moving parts.

## 5. Two small jets, rockets or a nitrous boost for take-off

**The idea is sound: a short burst of extra thrust is the cheapest way to shorten a take-off.** We compared seven ways, at full load:

![Take-off aids compared](figures/takeoff-aids.svg)

- **Rockets work best on paper.** They also cannot be stopped once lit, they carry fire next to fuel, and we found no approval path in any country studied.
- **Small jets** are thirsty, noisy, start slowly and dislike water. They are too weak to hold the aircraft up if the main engine stops. A US pilot would need a special rating.
- **Nitrous** pushes the engine beyond what its maker allows, at the moment you depend on it most.
- **Two electric motors with folding propellers**, one on each wing, shorten the grass run from 153 to 114 m and the hot-lake run from 258 to 167 m. That equals the two jets.

**Why the electric version is the better form of your idea**

- It still pushes when the main engine has stopped.
- Pushing with one side only turns the aircraft on water, which makes docking much easier.
- Its battery can sit in the bow, where a solo pilot needs ballast anyway.
- It has been tried: Burt Rutan's SkiGull carried two 12 hp electric motors for docking, said to be able to keep it flying for about 8 miles without the main engine.

**Why it is not in the first aircraft.** Bolted on, it adds about 40 kg. Resized, it is 122 kg and 14 % more fuel. It also adds high voltage near salt water and a battery that can burn. The first aircraft should show whether you need it. Flying 100 kg lighter does almost as much, for free.

## 6. Two seats, room to sleep, as light as possible

**Yes, and it is the best choice in the whole project.** Compared with four seats it saves 729 kg and 45 % of the fuel.

The floor behind the seats is 1.95 m long. Two people fit, heads forward, if the seats slide 35 cm forward and fold. It works because the main frame is an open ring and the fuel is under the floor.

**Three rules for sleeping aboard:** the engine is off, a carbon monoxide alarm is on, and there is fresh air. On water, one person stays on anchor watch.

## 7. Lithium-ion batteries, as in an electric car

**An electric car carries a heavy battery easily because the road holds it up.** An aircraft pays for every kilogram all the time, and it cannot recover energy by braking.

| For a 300 nm trip with reserve | Weight |
|---|---|
| Petrol | 60 kg |
| Battery holding the same useful energy | about 1,600 kg |

A battery of electric-car size (75 kWh, about 480 kg) would be heavier than everything X1 may carry, 318 kg, and would take it only about 100 nm.

**As emergency power it makes sense.** Holding height at about 56 kt takes 37 kW:

| Battery | Weight | Holds height for | Distance |
|---|---|---|---|
| 2.5 kWh | 15 kg | 3.5 minutes | 6 km |
| 4 kWh | 24 kg | 5.6 minutes | 10 km |
| 6 kWh | 35 kg | 8.4 minutes | 14 km |

These are ideal figures, so expect less. That is enough to reach a lake or field you chose earlier. It is not enough to fly home. The aircraft also glides: about 11 m forward for each metre of height, so 300 m of height already gives more than 3 km.

**If it is built:** a steel or ceramic-lined box outside the cabin, vented overboard, with its own temperature alarm, and never charged while someone sleeps aboard.

## 8. A hybrid engine

**Full hybrid: no.** Here the engine only makes electricity, and electric motors turn several propellers. Every step loses energy and adds weight: 377 kg heavier and 51 % more fuel for the same trip.

**Mild hybrid: yes, later.** That is idea 5 with idea 7: the petrol engine does the travelling, and a small battery gives a push at take-off or a few minutes of reserve. It is the only hybrid that pays on an aircraft like this one.

## What would change these verdicts

- Batteries that hold more than twice as much energy per kilogram, as finished packs you can buy.
- The scale model or first flights showing that take-off is too long. Then the boosters move forward.
- Sled tests showing that the shoe sticks in snow. Then skis come back, on fixed legs, as an option for winter.
- A finished weight below 850 kg. Then the Rotax 915 iS is enough.

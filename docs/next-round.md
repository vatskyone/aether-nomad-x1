# Next round for B3: a study before drawing

Portage, 31 December 2026. **Nothing on this page is drawn yet.** All numbers are our own *estimates* from `analysis/concept/upgrades.py` and the frame model. An engineer must check them.

## The proposed package

| | B3 today | With the package |
|---|---|---|
| Highest load at full weight | 4.2 G | 5.1 G |
| Hard landing without damage | 4.5 m/s | 5.5 m/s |
| Empty weight, with the 2.6 kg [found in the struts and wheel arms](audit-b3.md) | 665 kg | about 698 kg |
| Full weight | 980 kg | 1,010 kg |
| Load for people, bags and fuel | 315 kg | 312 kg |
| Stall, flaps down, full weight | 36.8 kt | 35.2 kt |
| Stall, two people, 60 L, no bags | 34.2 kt | 32.9 kt |
| Take-off run, full weight | 430 ft | 421 ft |
| Take-off run, two people, 60 L, no bags | 318 ft | 318 ft |
| Landing run, full weight | 479 ft | 428 ft |
| Highest altitude, full weight | 20,900 ft | 21,500 ft |
| Range, two people and 40 kg of bags | 515 nm | 516 nm |
| Cases that meet all limits | 98 of 100 | 98 of 100 |

**At today's full weight of 980 kg the package would meet the limits in only 78 of 100 cases,** because the extra weight takes the place of fuel. The higher full weight is part of the package, and it keeps the rule of 95 of 100. At 1,000 kg it would be about 93 of 100, so there is not much room to choose a lower weight.

B3 Plus gets the same parts. At 1,045 kg it would hold about 4.9 G instead of 3.9 and meet the limits in about 92 of 100 cases instead of 39.

## More G

25 % more, 5.5 G at 940 kg instead of 4.4. Side loads rise with it: the frame is checked with 25 % more load on fin and rudder.

| Part | Use of its strength at 5.5 G, if unchanged | Change |
|---|---|---|
| Wing beams, edges | 85 to 88 % | None for the wing of today. 11 carbon rods instead of 9 with longer tips |
| Wing beams, web | 102 % | Plywood 1 mm thicker |
| Front strut | 91 % | Thicker wall with longer tips |
| Wooden blocks at the front strut | 121 % | Larger blocks |
| Bolts at the wing root | 114 % | One size up |
| Frame | up to 122 %, 59 of 99 groups too weak | About 12 kg more steel, with the harder landings |

At 5.0 G the frame needs about 6 kg instead of 12. 6 G would cost far more, and people and cargo become the limit. The flying speeds stay as they are. Gusts and mistakes are what the reserve is for.

## Flaps of 60 or 80 degrees

| Flap angle | Stall, full weight | Slope with the engine idling | Climb with full power, flap still down |
|---|---|---|---|
| 40° | 36.8 kt | 8.7° | 3.1 m/s |
| 50° | 36.6 kt | 9.9° | 2.6 m/s |
| 60° | 36.8 kt | 11.0° | 2.2 m/s |
| 80° | 37.8 kt | 12.6° | 1.4 m/s |

Beyond about 50 degrees a flap with one slot is a brake: the air lets go of it. At 2,000 m on a hot day an aircraft with 60 degrees would hardly climb, and with 80 degrees it would sink. That matters when a landing has to be broken off. Cessna went the other way and [limited later models to 30 degrees](https://avweb.com/features/flap-settings/). The Carbon Cub UL uses [15, 30 and 50 degrees](https://www.aopa.org/news-and-media/all-news/2024/august/pilot/aircraft-carbon-cub-ul).

**Proposal: 15, 30 and 55 degrees, with a small fixed vane in front of the flap.** The vane makes a second slot, so the air follows the flap further down. [NACA tests](https://ntrs.nasa.gov/citations/19930092822) of double slots found more lift than with one slot. I count about 1.1 kt less stall speed for 2 kg. Tunnel or flight tests must confirm it.

What it needs: a new crank, because today the lever would have to turn about 110 degrees; a longer lever, as the pull at the hand is already about 20 kg by a rough estimate; a low speed limit for the last step; and a new check of the tailplane, because the flap pushes the nose down.

## Controls

- **Two sticks, one in front of each seat,** joined by a tube under the floor. This frees the middle and should solve the grip that touches the tall pilot. The right stick must come off so that the seat can fold. About +1.2 kg.
- **Throttle on a console between the seats,** as a lever that goes forward for power. A button on its side releases a fine row of teeth, about 3 degrees apart. The teeth must slip when pushed or pulled hard, so a stuck button can never lock the engine power. 75 % power has no fixed place, because it moves with altitude. A sliding marker shows it instead. The propeller lever and the mixture sit beside it.
- **Flap lever hanging from the roof, with a button and steps.** The place decides which hand does what. With the throttle in the middle, the right hand is on the throttle and the left hand on the stick. A flap lever on the far left would make the pilot change hands on the stick while landing or breaking off a landing. In a Super Cub the left side works because the throttle is on the left as well. **Proposal: roof, just right of the pilot's head,** where the right hand goes from throttle to flap.

## Harder landings

5.5 m/s has 49 % more energy than 4.5 m/s.

| | Today | Proposed |
|---|---|---|
| Travel of the main wheels | 29 cm | 35 cm |
| Peak load on a main leg at 5.5 m/s | 6.9 times the parked load, metal hits metal | 4.8 times |
| Stroke of the tail wheel damper | 89 mm, hits the end at 5 m/s | 114 mm, just enough at 5.5 m/s |

The parked height stays the same: 4 cm of the travel are added below and 2 cm above. A foam that crushes goes under the seats, since people would feel about 5.5 G. The tail wheel leg and its fold need a new drawing.

## Fins under the wing tips

| | Stall | Take-off run | Highest altitude | Weight |
|---|---|---|---|---|
| Fins of 35 cm, pointing down | no change | no change | +300 ft | +2.5 kg |
| Tips 40 cm longer on each side | -1.1 kt | -26 ft | +1,300 ft | +6 kg |

Fins pointing down also come close to bushes and the ground when a wing drops. **Proposal: longer, rounded tips that bolt on,** so a damaged one can be changed in the field. The wing becomes 12.6 m wide.

## Slower, higher, shorter: other options

| Option | Stall | Take-off run | Highest altitude, full weight | What it costs |
|---|---|---|---|---|
| Slats that slide out | -1.8 kt | -34 ft | -200 ft | 15 kg, 14 nm, parts that can jam or ice up |
| Fixed slats | -1.8 kt | -30 ft | -1,300 ft | 10 kg, 7 kt, 65 nm |
| 180 hp engine | none | -39 ft | +2,100 ft | 12 kg, 20 nm, a dearer engine |
| Turbo that only replaces thin air | none at sea level | none at sea level | +10,000 ft | 25 kg, more heat and upkeep, its own engineering |
| Every 10 kg less | -0.2 kt | about -8 ft | +270 ft | Two people, no bags |

The altitudes are calculated with 100 ft per minute of climb left and are on the hopeful side. Above 12,500 ft oxygen is needed anyway, so more altitude is useful as climb in hot mountains, not as cruise height. The turbo stays an optional mountain kit.

## Reliability, repair and spare parts

1. First the open points from [the big check](audit-b3.md): the lower ends of the wing struts need more room for their bolts, and the new cable wheels need a wear test.
2. The same part left and right wherever possible: struts, wheel arms, dampers, wing tips, flaps.
3. Few bolt sizes, all standard aircraft bolts, and a list of spares to carry.
4. Dampers, wheels, brakes and cables from at least two makers.
5. Openings to look at every cable wheel, hinge and strut bolt without taking off fabric.
6. A stick shaker or a simple angle-of-attack gauge as a stall warning. Stalls close to the ground are a leading killer in this kind of flying.

## What gets heavier

| Change | Weight |
|---|---|
| Steel frame, 5.5 G and harder landings | 12.0 kg |
| Wing beams, stronger and longer | 5.4 kg |
| Skin, ribs and ends of the longer wing | 5.0 kg |
| Struts, bolts, wooden blocks | 1.9 kg |
| Main dampers and mounts | 3.5 kg |
| Tail wheel damper | 0.6 kg |
| Engine mount | 0.5 kg |
| Vane at the flap | 2.0 kg |
| Two sticks | 1.2 kg |
| Lever console | 0.6 kg |
| Foam under the seats | 0.5 kg |
| **Together** | **33.2 kg** |

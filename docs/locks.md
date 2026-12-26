# Small locks: door pins, seat lock and aileron tabs

Portage, 26 December 2026. **A first calculation, not a proof.** Every number is an *estimate* from `analysis/concept/locks.py`, for the parts as they are drawn. An engineer has to check it, and the pull tests below will settle it.

## In short

- **The first seat lock was far too weak.** At the push I ask for, 500 N at the top of the seat back, its one small pin was at five times its limit. There are now two pins, one on each side, joined by a cable. One knob still frees both.
- **The door pins could bend.** Only their top was held, 57 mm above the hole. Now the housing holds each pin at two heights, the lower one just above the hole.
- **The aileron tabs were strong enough, but too loose.** Play at the back edge can start a tab shaking. The hinge wire is thicker and its holes have to fit closely.
- Price: about 0.6 kg on either version. The cabin keeps its shape.

## How to read the numbers

A share of 100 % means that the part would just break or bend at 1.5 times the largest load I expect, with 15 % more for joints. Below 100 % is fine on paper.

| | First drawing | Now |
|---|---|---|
| Door pin, bending | 105 % | 20 % |
| Door, plywood block behind the screws | not drawn | 86 % |
| Seat lock, pin and plates | 525 % | 85 % |
| Seat back, hinge pins | 129 % | 71 % |
| Seat back, side tubes | 183 % | 92 % |
| Aileron tab, horn | 50 % | 50 % |
| Aileron tab, rod | 45 % | 45 % |
| Play at the back edge of the tab, share of its depth | 14 % | 0.6 % |

## Doors

The pins matter when the main latch is open. I count the full pressure of the air at 145 kt as a pull on the door, 2,600 N, half on the hinge at the top and half on the two pins. That is on the careful side. A 90 kg person thrown against the door at 1.5 G gives less. That G comes from the [old rules for small aircraft](https://www.govinfo.gov/content/pkg/CFR-2011-title14-vol1/pdf/CFR-2011-title14-vol1-part23.pdf), paragraph 23.561. The same rules want a lock against opening by accident, and a door that opens from inside and outside even when locked.

- **Both pins have to be in.** With the latch open and only one pin in its hole, the plywood block would tear out at 173 % of its limit.
- Each spring has to push with at least 8 N, so take springs of about 10 N. The red grip then stays easy to lift.
- The pins are still loose in the frame, by 1.6 mm, so that a bent frame does not trap them.

## Seat back

- **One pin alone is not enough** for the full 500 N: 170 %. Look at both red rings after you fold the seat. If you see red on either side, it is not locked.
- The pins must be hard steel, as strong as an aircraft bolt. Many bought spring pins are softer, so ask for the data sheet.
- 30 kg of bags on the folded back may be thrown upwards with 3.4 G before they push harder than that. Strap the bags to the floor all the same. The seat lock is not made to hold bags in a crash.
- When the back is upright, its stops carry a person who leans back in a 4.2 G pull-up: 82 %, in the side tubes.
- The shoulder belts go to the steel frame, not to the seat back.

## Aileron tabs

The strongest load is not the air but a hand: 100 N on the back edge, by someone who pushes the aircraft around. In flight the air gives about 236 N spread over the whole tab in a dive.

The [FAA's guide against shaking](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC23-629-1b.pdf) allows play of 1 % of the tab's depth when a tab is this long, here **0.7 mm at the back edge**. The first drawing had 10 mm, because the holes were cut wide. Now the wire is 2.4 mm thick in holes of 2.5 mm, and the rod has bought ends without play. The guide behind it also asks that the tab swings on its own at no less than 33 times per second. I get about 180.

If a rod breaks, the tab is free and could shake. So check both rods and their bolts before every flight.

## To test before the first flight

| Test | Pass |
|---|---|
| Pull the shut door outwards at the lower edge with the main latch open, 2,000 N | Nothing bends for good |
| Push the top of the seat back with 750 N, upright and folded, both ways | Stays locked, no lasting bend |
| Hold the aileron and move the tab's back edge by hand | No more than 0.7 mm |
| Hang 15 kg on the tab's back edge at the horn | Nothing bends for good |
| Lift the red grip with the door bumped and dirty, with gloves | Opens within 5 seconds |

## Not covered

- How the pins and springs wear, and whether ice can hold them.
- The strength of the foam and glass of the door itself, and the door pulled out by a real side slip. Both need tests.
- Vibration from the engine, see [its own page](vibration.md).

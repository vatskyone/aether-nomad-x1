# Phase 1 guide: prove the shape small

> **Written for the amphibian B1.** For B2, use the cabin sizes in the [plan](../PLAN.md), section 13, and leave out the water, hull and shoe tests until the float kit.

Version 1, 22 December 2026. For Phase 1 of the [plan](../archive/plan-b1-amphibian.md#12-the-phases-and-when-to-stop). Time: 9 to 12 months. Money: USD 2,000 to 8,000.

> The numbers here come from the [model](../../analysis) of baseline B1. They are targets for tests, not proof. Nothing you build in this phase will ever carry a person in the air.

## What this phase has to tell you

| Question | Test | Good enough when |
|---|---|---|
| Do two people fit, sleep and get out? | 1. Cabin mock-up | both slept a night, each exit works in 10 seconds |
| Can you make a hull panel that is light, strong and tight? | 2. Panels and sealed box | holds 330 kg, no water inside after a month |
| Do big soft tyres really help? | 3. Tyre pull test | big tyre needs at least a quarter less pull in soft sand |
| Does the belly slide on snow, and start again after a stop? | 4. Shoe pull test | pull below 15 % of the load |
| Does the hull float level and leave the water cleanly? | 5. Small float model | level at every loading, no bouncing |
| Does the whole shape fly and forgive mistakes? | 6. Quarter-scale model | see its list |

Do them in this order. Tests 1 to 4 are cheap and can stop the project early.

**Safety.** Epoxy: gloves, long sleeves, open window, no bare skin. Sanding glass or foam: a P100 or FFP3 mask. Never cut polyurethane foam with a hot wire: the smoke is poisonous. On the water: life jacket and a second person. Model propellers: treat them like an open saw.

## 1. Cabin mock-up (3 to 4 weekends, about USD 300)

![Six frames](../figures/cabin-frames.svg)

1. Cut the six frames from cheap plywood or chipboard. Sizes are inside sizes: [cabin-frames.csv](cabin-frames.csv).
2. Stand them on a flat floor at the distances given under each frame. Join them with battens.
3. Cover sides and roof with cardboard. Cut the door openings where you think they should be, one on each side.
4. Put in two real car seats, a broomstick as control stick, and cardboard instruments. Tape a line 40 cm below the door sill: that is the calm water level.
5. Add a wooden box 32 cm deep in front of the nose to see what the pilot can and cannot see over it.

**Then try, and write down:**

- Sit in it for two hours, both of you, in winter clothes.
- Slide the seats forward, fold them, and sleep a full night.
- Get out in the dark: 10 seconds, each door, each person. Then with one door blocked.
- Load your real camping bags. Weigh them.
- Note every place where a head, knee or elbow touches. Change the frames, not yourself.

**Result:** corrected frame sizes, real weights, and door positions.

## 2. Panels and the sealed box (4 weekends, about USD 400)

This is where you learn whether you like the work.

**How hard does water hit?** In a hard landing it can press on a small patch of the belly with about 7 tonnes per square metre. That comes from the [older US rule for seaplanes](https://www.risingup.com/fars/info/part23-533-FAR.shtml), at our landing speed.

**Make four panels,** 300 mm wide and 600 mm long:

| Panel | Inside | Skins |
|---|---|---|
| A | 20 mm closed-cell foam | glass cloth and epoxy, two layers on each side |
| B | the same | four layers outside, two inside |
| C | 6 mm plywood | one layer of glass and epoxy on each side |
| D | your choice after breaking A to C | |

Weigh cloth, resin and finished panel. Write down your hours.

**Bend them.** Lay each panel across two supports 250 mm apart. Press in the middle through a wooden block 100 mm wide with rubber under it. A 2.5 m beam as a lever turns 70 kg in a water barrel into 350 kg.

- **Pass:** it holds 345 kg with no crack, no sound and no dent, and breaks above 515 kg.
- These loads bend the panel as much as the water pressure above does. The engineer will set the final ones.

**Make one sealed box,** 300 × 300 × 150 mm, from the best panel, the way the hull will be made:

1. Round the corners, fill them with thickened epoxy, and cover each seam with two layers of glass cloth, inside and outside.
2. Coat the whole inside with resin. Sealed wood and foam cannot drink.
3. In the top, fit a round screw-in hatch as used on small boats. In the bottom, glue in a solid block and drive a screw into it, but not through it. That is how the keel shoe will be held.
4. Put a dry sponge inside, weigh the box, and hold it under water with stones for a month.

- **Pass:** the sponge is dry and the box weighs at most 2 % more.
- **Leak finder:** press air in with a hand pump, very gently, and brush soapy water on the seams. Bubbles show the hole. The real hull will be tested the same way, one compartment at a time.

## 3. Tyre pull test (1 weekend, about USD 300)

An ordinary quad-bike tyre marked 26×10-12 has the size of our main tyre. It is cheap and good enough for this test. **Never fly on one.**

1. Build a small trolley with two such tyres at 0.7 bar. Load it with 400 kg of sandbags or water cans.
2. Pull it at walking pace with a luggage or crane scale in the rope. Read the steady pull, not the first jerk.
3. Repeat with small tyres, about 20×8, at 1.4 bar.

| Ground | Model assumes, big tyres | Model assumes, small tyres |
|---|---|---|
| Short grass | 5 kg per 100 kg of load | 5 kg |
| Firm sand | 6.5 kg | 8 kg |
| Soft wet ground | 13 kg | 19 kg |
| Soft sand | 16 kg | 23 kg |

Send your numbers into the model. If soft sand needs more than 25 kg per 100 with big tyres, take soft sand off the list of surfaces.

## 4. Shoe pull test (1 or 2 days, about USD 100)

1. Take a board of 0.20 × 0.80 m with the front bent up. Screw a 6 mm sheet of slippery plastic (UHMW polyethylene) under it.
2. Load it with 50 kg and pull with the same scale over dry snow, wet snow, ice, wet grass and sand.
3. Leave it standing for an hour, then overnight, and pull again.

The model assumes 8 kg of pull per 100 kg on dry snow and 14 on wet snow. The third step matters most: a shoe that freezes to the ground leaves you stranded. If it sticks, test wax, a pattern of grooves, or parking on boards.

## 5. Small float model, one tenth (2 weekends, about USD 100)

1. Carve the hull from foam. Multiply the sizes in [quarter-scale-hull.csv](quarter-scale-hull.csv) by 0.4. Add the two side floats. Seal with paint made for foam.
2. Place weights until mass and balance point match one row. Then float it.

| Loading | Mass | Balance point from the nose | Depth of the keel in the water |
|---|---|---|---|
| Two people, bags, full fuel | 980 g | 322 mm | 41 mm |
| Two people, bags, little fuel | 909 g | 324 mm | 40 mm |
| One light person, little fuel | 749 g | 340 mm | 36 mm |
| Parked, nobody aboard | 689 g | 350 mm | 35 mm |

3. Push one side down by 10 degrees and let go. It must come back.
4. Tow it beside a boat, or with a rod from a dock, on calm water. Tie the line at the height of the propeller.

**Pass:** depth within 5 mm, bow slightly up, no bouncing from 1 to 4.5 m/s, and a pull that never passes 210 g. The model expects a peak of 180 g near 2.5 m/s.

## 6. Quarter-scale model (4 to 6 months, about USD 1,500 to 4,000)

A model of this size can kill. Fly it only at a club, with their approval and insurance, and let an experienced model pilot do the first flights. The motor must stop by itself when the radio signal is lost. Keep people far away and never stand in line with the propeller. Many countries have a weight limit for models, so ask before you build.

| What | Target |
|---|---|
| Span, length, weight | 3.0 m, 2.18 m, 15.3 kg |
| Wing width front to back | 375 mm |
| Propeller | 445 mm, giving 52 N of pull standing still |
| Balance point | 800 to 876 mm behind the nose |
| Main tyres | 165 mm across, 63 mm wide, soft |
| Slowest flying speed, flaps down | about 10 m/s. Expect it a little higher: small wings stall earlier. |
| Tow test | pull peaks at 28 N near 4 m/s |

**Order of tests.** Float. Tow. Taxi on water. Fly from grass. Fly from water. Then the failures:

| Failure test | Pass |
|---|---|
| Open one compartment to the water, then each pair of neighbours, cabin included | floats upright, door sill at least 45 mm above the water |
| Cut the power in a climb, and add full power when slow | the nose moves, but one hand can hold it |
| Slow down until it stalls, straight and in a turn, high up | it can be recovered every time. Small wings stall differently, so this does not prove that the real wing stalls gently. |
| Land on water with the wheels down, 20 times, from slow to normal speed | it stays upright; count every flip and film each one |
| Land with one side float in a wave | it straightens out |
| Stand it on a table with the wheels held at keel height | it stands level: this is the snow position |
| Roll it over a 75 mm step at take-off speed | nothing bends, the nosewheel does not dig in |

Film everything from the side. Slow the film down by half: that is how the full-size aircraft will move.

## Write it down

One line per test: date, what you did, the number, pass or fail, one photo. Put the numbers in the [assumptions register](../registers/assumptions.csv) and run the model again. Then open Gate 1 in the [plan](../archive/plan-b1-amphibian.md#12-the-phases-and-when-to-stop) with facts on the table.

# Version B3-X

**Correction, 23 December 2026:** the wing spars and front strut as drawn are too weak for this weight and must change. See [stronger B3](stronger-b3.md).

Portage, version B3-X, 23 December 2026. **Drawn as a detailed 3D model and flyable in the simulator.** It takes the engineering of [B3](version-b3.md) and the look of the reference picture, as exactly as possible. It is a separate version, so both can be compared.

## What it must show

| Area | From the picture |
|---|---|
| Windows | Large windscreen with a black frame; front side window with a sharp slanted lower corner; door window; triangular rear window; two low windows with round corners |
| Wing | Straight and flat, same width all along, black nose, black tips cut at an angle, red bands beside charcoal blocks |
| Body | Higher and deeper cabin, charcoal belly rising to the nose, white panel low in front of the wheel leg, visible panel joints and small screws |
| Rear body | Slim, thin red line with a kick at its front end, long dark compartment on the side, black air scoop on top |
| Main wheels | Fixed. Very round, wide tyres with chunky blocks, deep black rims, two bare metal tubes per side |
| Tail wheel | Tall leg with braces, small wheel in a fork, folds away in flight |
| Tail | Fin with charcoal front, white middle, red upper rudder; tailplane with black nose and slanted black tips |
| Lights | Rugged lamps in black housings on the wing nose, pointing slightly down; light bar on the cabin roof |
| Antennas | Whip antenna behind the windscreen, small ones on roof and belly |
| Engine and propeller | Black engine top, large dark air inlets, black pointed spinner, three black blades with red tips |
| Small parts | Door latch, side vent, belly pod, step, strut feet, red mark on the engine cover |

## How it meets its limits

**Target: at least 90 cases of 100. Calculated: 93 at the planned weight, but only about 80 at the weight of the 3D model** (see below). The limits are the same as for B3. Two changes do it:

1. **A full weight of 930 kg instead of 900,** as B3 now has. The wing was already sized for 940 kg, because of the float kit. Wheel legs, dampers, brakes and frame must now be drawn for at least 930 kg too. The aircraft itself does not get heavier: with 180 kg of people and bags and full tanks it weighs about 895 kg. The 30 kg are room in case it comes out heavier than planned.
2. **Shape the visible parts so that air flows around them.** They keep the look, but are smooth where the picture does not show it.

| Case | Empty | Full weight | Meets all limits, of 100 |
|---|---|---|---|
| B3-X | 621 kg | 930 kg | 93 |
| B3-X built plainly, at 900 kg | 621 kg | 900 kg | 60 |
| B3-X shaped, at 900 kg | 621 kg | 900 kg | 70 |
| B3-X built plainly, at 930 kg | 621 kg | 930 kg | 81 |
| B3-X, if only half of the shaping works | 621 kg | 930 kg | 87 |
| B3-X, 10 kg heavier than planned | 631 kg | 930 kg | 86 |
| B3-X with an ignition that saves 4 % fuel | 621 kg | 930 kg | 97 |

It has little reserve: with half of the shaping, or 10 kg too much, it falls below 90. **An electronic ignition is the spare card.** Four percent less fuel is an assumption, and the propeller maker must approve it with this engine.

| At 930 kg | B3 | B3-X | Must | B3-X's chance |
|---|---|---|---|---|
| Take-off run, short grass | 128 m | 129 m | 200 | 100 % |
| Take-off run on a hot mountain strip | 245 m | 246 m | 300 | 100 % |
| Climb at sea level | 5.2 m/s | 5.1 m/s | 3 | 100 % |
| Normal cruise | 113 kt | 110 kt | 100 | 100 % |
| Fuel at 90 kt | 13.2 L/100 km | 13.7 L/100 km | 15 | 95 % |
| Useful load | 308 kg | 296 kg | 235 | 100 % |
| Range with 180 kg | 441 nm | 418 nm | 300 | 97 % |
| Stall, landing flaps | 37 kt | 37 kt | 45 | 100 % |

What each part of the look costs, in kilograms and in drag area (1 = 10 cm²). All are own guesses until drawn:

| Part | Weight | Drag, built plainly | Drag, shaped |
|---|---|---|---|
| Bare metal wheel legs: oval tubes instead of round ones | -3.0 kg | 30 | 8 |
| Light bar on the roof: low, with a smooth nose and tail | +2.0 kg | 10 | 4 |
| Lamps on the wing: housings that blend into the wing nose | +1.6 kg | 10 | 5 |
| Air scoop on the rear body: low and closed at the back | +0.8 kg | 6 | 3 |
| Higher cabin and new windows | +4.0 kg | 12 | 12 |
| Tall folding tail wheel leg | +4.0 kg | 0 | 0 |
| Side compartment, belly pod, step | +1.5 kg | 4 | 4 |
| Antennas | +0.4 kg | 3 | 3 |

The stability margin stays between 8 and 15 %, with the tall tail wheel leg counted.

## What the 3D model showed

**It comes out about 17 kg heavier than planned.** Adding a guessed weight for every drawn part gives 638 kg empty, not 621. Then it no longer reaches 90 of 100:

| Case | Empty | Full weight | Meets all limits, of 100 |
|---|---|---|---|
| B3-X at the weight of the 3D model | 638 kg | 930 kg | 80 |
| The same, at 940 kg | 638 kg | 940 kg | 86 |
| The same, at 940 kg and with that ignition | 638 kg | 940 kg | 93 |

So the target needs **both**: a full weight of 940 kg, which the wing is already sized for, and an ignition that saves fuel. Saving about 15 kg would do it too. This is a proposal, not yet decided.

| Group, guessed | kg |
|---|---|
| Engine and propeller | 176.0 |
| Wing and struts | 115.1 |
| Body, doors, windows, lights | 93.7 |
| Seats, controls, electrics, parachute, bolts | 86.7 |
| Main wheels and legs | 68.0 |
| Steel frame | 42.5 |
| Tail | 26.5 |
| Fuel system | 18.7 |
| Tail wheel | 10.7 |

- **The tall tail wheel leg fits.** Parked, the aircraft stands 9 degrees nose up. The leg folds forward by 100 degrees behind two doors. Nothing yet stops the doors from closing on a leg that is down: that needs a simple interlock.
- **No clashes were found** at rest and with each moving part through its travel, in a mesh check. The stricter check, which B3 passes, still finds 107 pairs of parts that touch or overlap in B3-X. The ones it names are mostly skins and frame tubes, as they were in B3. They are not measured or fixed yet.
- **It differs from the picture in four places.** The body is taller for its length, because people must fit. The wheel legs sit ahead of the door. The wing struts meet the body behind the door. And the picture's own perspective is not consistent, so no view fits it exactly.
- **Check first with an engineer:** the balance when loaded far back, the tail leg with its brace and lock, then the fittings of wheel legs and struts.

## Where the picture and the aircraft disagree

- **A tall tail wheel makes landings faster.** B3 stands 13 degrees nose up. With the tail as high as in the picture, about 7 degrees, the wing cannot reach its full lift on three wheels, and touchdown rises from about 37 to 42 kt. **Decided:** a tall leg that settles lower when parked, at about 9 degrees nose up, for about 40 kt.
- **The leg has to fit when folded.** A longer leg needs a longer opening in the slim tail. This decides whether it folds backwards or forwards.
- **Lamps on the wing nose** disturb the air over the wing. They sit outside the propeller wind, and their shape needs care.
- **Two-part doors** must still fold up under the wing with the new window shapes and struts.

## In the flight simulator

B3-X can be chosen under Aircraft and weather, with its own shape, planned weight, drag and tall tail wheel leg. It flies at the planned 621 kg. B3 flies at 662 kg, with its stronger wing, legs and frame. B3-X does not have those changes yet.

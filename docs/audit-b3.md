# The big check of B3

Portage, 26 December 2026. Every tube of the frame and every part of the drawing was checked for one question: **could somebody build it like this, and does everything have its place, its purpose and something that holds it?** This is a check of our own drawing by our own programs. It proves nothing about strength in the real world. An aircraft engineer still has to go through all of it.

## The result

- **The frame could not have been built as drawn.** The pilot and passenger seat posts had no weld at all, the fin post stood loose in the tail post, and all tubes were solid bars. This is corrected.
- **Many parts only touched their neighbour,** with no bolt or screw. They have them now.
- **A few parts were missing:** the speed probe, the parking brake, the starter relay with main fuse, a breather hose for the engine and a ground strap.
- **One tube was too weak** once its crossings were counted correctly: the floor brace behind the seats was at 105 % of its limit. It has a thicker wall now.
- **Seven things stay open,** see the end of this page. The cable wheels at the wing root, first on that list, are redrawn. They still need a check by an engineer and a wear test.

B3 still weighs 662 kg empty. B3 Plus now rounds to 673 kg instead of 672.

## The frame, tube by tube

| Found | Now |
|---|---|
| Tubes drawn as solid bars | Hollow, with the wall of the size that can be bought |
| Two braces and two battery bars left over from older versions, holding nothing | Removed |
| Seat posts, strong points for the floats and engine fittings without a weld | 146 seams added, 5.8 m in all |
| More than 30 pieces of weld hanging in the air | Removed |
| Long tubes with a sharp kink | Real bends, with a radius of at least three times the tube |
| One brace drawn through another tube | Two pieces, welded on both sides |
| Two floor braces that missed their corner | Moved into the corner |
| Four corner plates missing at the tail and under the front seats | Drawn, 142 in all |
| Fin post loose inside the tail post | A sleeve between them |
| Seven places where tubes cross and touch, but were not joined in the calculation | Joined and welded |
| Places to hang the dashboard cut into a main tube | Two welded cups beside the tube |

The frame is now 237 tubes, 123 m in all. A workshop can start from two lists:

- **[Cut list](data/b3-frame-cut-list.csv):** for every tube the size to buy, the length, what each end is cut to fit, and the bends.
- **[Splices](data/b3-frame-splices.csv):** the 32 places where one long tube goes on into the next, and how. At 20 of them the size changes, so they need a sleeve or a step.

**Do not cut steel from these lists yet.** The lengths after the cut are estimates, good to a few millimetres. The usual way is to fit each tube by hand in a jig.

## Struts, wheel arms and engine mount

Added on 31 December 2026. These parts were still drawn as solid bars, although the calculation treats them as tubes. Now they are hollow too, in B3 and in B3 Plus, with the walls from the calculation. Each hollow stops at the wall of the tube it is welded to, or just before an open end, where a small cap closes it.

| Part | If built as it was drawn | Listed before | Drawn and listed now |
|---|---|---|---|
| Wing struts, each side | 26.7 kg | 5.05 kg | 5.32 kg |
| Wheel arm, each side, without the brake caliper | 32.2 kg | 7.52 kg | 8.28 kg |
| Engine mount | 10.7 kg | 5.00 kg | 4.07 kg |
| Helper struts, each side | 4.3 kg | 1.20 kg | 1.79 kg |
| Tail braces, both sides | 7.2 kg | 1.60 kg | 1.48 kg |

- **[Parts list of these tubes](data/b3-strut-arm-mount-tubes.csv):** size, wall, length, ends and weight of every piece, and where each size comes from.
- **The hollow drawing showed three faults that the solid one had hidden:**
  - The steel ends of the wing struts reached only the first of the five bolts. They are now thin steel sleeves that reach past the last bolt.
  - The main tube of the wheel arm hardly touched the hinge tube, and the brace only on one side. Both now run up to it, with new weld seams.
  - The collar on the rear strut was 6 mm too wide, left over from an older, thicker strut. An aluminium liner fills the gap.
- **The weld seams on these parts** were listed too light as well. Together, all these changes add about 2.6 kg to the listed parts.

**These sizes are my assumptions, because the calculation does not give them:**

1. Steel sleeves in the strut ends: wall 0.94 mm, 122 mm deep in front and 78 mm behind, closed by a steel disc of 5 mm. The way of the load from the plates through the disc into the sleeve is not calculated.
2. Steel rings of 12 mm in the ends of the hinge tube. They hold the bronze bushes, which are 6 mm smaller than the tube inside.
3. The short tube between the main tube and the axle collar: wall 2.4 mm, as in the main tube.
4. Rings around the four bolt heads of the engine mount: wall 1.8 mm. They close the tube ends that the room for the bolt head cuts open.
5. The tie between the two helper struts: wall 0.9 mm, as in the helper struts.
6. The aluminium liner in the rear collar, and the end caps of 1 to 3 mm.

**This is a drawing for an engineer to review. Do not cut metal from it.**

## What holds what

| Part | Held by | Was it missing? |
|---|---|---|
| Fuel tanks in the wing | Two straps per tank (four in B3 Plus), each with arms screwed to blocks in both wing beams | The arms and screws were missing |
| Small tank behind the seats | Four bolts through longer feet | Yes |
| Fuel pump, fuel filter, cabin heater | Plates with four, two and four screws in the firewall | Yes |
| Middle locker | Four tabs with screws. It was also a solid block and is now a box | Yes |
| Exhaust pipes | Two nuts on each of the four flanges | Yes |
| Starter, injection, ignition, propeller control | Two bolts, four nuts, and ears with nuts | Yes |
| Brake discs | Six screws each | Yes |
| Propeller nose cone | Eight screws | Yes |
| Body shell, floor, firewall, windscreen, tail box | Screws every 10 to 25 cm into the frame | Partly |
| Pedal bearings | Were aluminium, glued to nothing. Now steel, welded to the frame | Yes |
| Cable wheels at the wing root | Two steel plates each, welded to the frame, and one bolt of 6 mm with nut and split pin | Too small, held on one side only |
| Cables of the rudder | Forks with pins at the rudder | Yes |
| Catch of the open door | A plywood board inside the wing. It was screwed to thin fabric before | Yes |
| Dials | Four screws each | Yes |
| Cable of the cooling flap | Bent closer to the firewall. The right pedal touched it at full rudder | Rubbed |
| Link of the stick | A ball at both ends. With one ball it jammed with the stick back and to the side | Jammed |

## Not drawn, but counted in the weight

These small things exist in the list of weights, but not in the 3D model. The builder needs them:

- screws of the landing lights, of the balance weights and of the left wing tip lamp
- wires to the lamps, and the sockets for the headsets
- small tanks for the brake fluid on the pumps
- finger-shaped strainers inside the fuel tanks
- temperature probes on the engine
- the metal plate with the name and number of the aircraft
- glue lines and rivets of wing ribs, skins and fabric

## Still open

1. **The cable wheels at the wing root are redrawn, but not tested.** They were 19 to 24 mm and are now 36 mm, see [below](#the-cable-wheels-at-the-wing-root). An engineer has to confirm the wheel size and the brackets, and a cable has to run on a test bench before anyone builds the controls. It is risk H-52.
2. **A few parts still touch when joints move.** Most of them are solved now, and the rest are listed with a reason under [moving parts](#moving-parts-that-touched).
3. **With the stick pulled all the way back, its grip reaches 2 cm into the seated figure of the tall pilot.** A real belly gives way a little, but full stick is needed for the shortest landings. Try it in the cabin mock-up, and bend the arm of the stick if it is tight.
4. **Shaking looks worse than before.** With the crossing tubes joined, the first estimate for the bar under the parachute falls from 1,055 to 98 hours in flight, with a factor of 8 on top. Thicker bars only moved the problem to the next one. The answer can only come from [measuring the frame with the engine running](vibration.md).
5. **Weights are partly from makers and partly our own estimates.** Every bought part should go on a scale when it arrives.
6. **The lower ends of the two wing struts sit too close together.** The first bolt of the front strut just touches the rear strut, so its nut or head has no room. The struts have to stand further apart there, or the bolts have to point another way. This was already so in the solid drawing.
7. **The 2.6 kg of the struts, arms and mount are not yet in the 662 kg.** With them B3 would weigh about 665 kg empty. I did not change it here, because range, take-off and the simulator all follow from that number.

## The cable wheels at the wing root

Added on 31 December 2026, for B3 and B3 Plus, which share these parts. **This is a check of the drawing only. Nothing is built or tested, and an aircraft engineer still has to review it.**

Each aileron has two cables. They come up the cabin wall behind the door, turn forward past the wing post, and turn again out into the wing. That takes four wheels per side. One more wheel in each wing leads the cable around the fuel tank.

| Wheel, measured in the groove | Before | Now |
|---|---|---|
| Inner wheels at the wing root, 4 | 24 mm | 36 mm |
| Outer wheels at the wing root, 4 | 19 mm | 36 mm |
| Wheel in the wing beside the tank, 2 | 31 mm | 36 mm |

**Where the 32 mm come from:** from this page, as my own proposal. I found no rule that names this number. One maker's list has a wheel for this cable with a groove of 31.9 mm, which is close. An engineer has to say which size is enough. 36 mm is 12 times the cable.

![The new wheels on the right side, seen from four sides, with the wing post and roof braces](figures/b3-wing-root-cable-wheels.png)

**What changed:**

- **The cable stays 3 mm.** The first idea was a thinner cable. One of 2.4 mm would stretch about 1.6 times as far, and the ailerons need a stiff cable. The larger wheels fit without it.
- **New path:** the balance cable leans back by 27 mm on its way up, so the two inner wheels stand one behind the other. The two outer wheels sit on one bolt in front of the wing post.
- **New brackets:** steel plates on both sides of every wheel at the wing root, where one arm held it on one side before. A pin beside each groove keeps a slack cable in place.
- **The tensioners in the wing moved 4 cm outward.** At full stick, one of them would have reached the wheel beside the tank.

**Room around the parts, measured in the 3D model:**

| From | To | Smallest gap |
|---|---|---|
| Wheels and their bolts | Fuel line | 5.9 mm |
| Wheels and their bolts | Skin under the wing | 8.0 mm |
| Wheels | Frame tubes | 14 mm |
| One pair of wheels | The next pair | about 5 mm |
| Brackets | Fuel line | 7.0 mm |
| Cables at the wing root | Frame tubes | 4.1 mm |
| Cables at the cabin wall | Seat belt | 1.5 mm. Tight, but more than before |
| Cables and tensioners in the wing, whole travel | Cross tube of the wing | 4.8 mm |
| Cables and tensioners in the wing, whole travel | Ribs | 5.1 mm |
| Foot of the wheel in the wing | Skin under the wing | 3.2 mm, as before |

**No new part contact** appears in either aircraft. The five small overlaps that the program still lists are weld seams at the exhaust, the tail and the wheel arms, and have nothing to do with this change. I also moved every joint of both aircraft through its range at 13 or 14 positions. That gives 57 contacts, the same 57 for B3 as before this change. One of them is at the aileron wheel in the wing: it slides 9 mm with the flaps, but the drawn cable stays still, so they overlap by 2.6 mm on the screen.

The cables move 74 mm each way at full stick. The cables only slide along their own line, so I checked the whole path of the thick tensioners, not only the middle position, with flaps up and down.

**First strength estimate:** for a hard push of 300 N on the stick, 200 N of tension already in the cable (my guess) and 1.5 times on top, one wheel carries about 1,100 N. The highest stress in bolts, bars and plates is then up to about 350 MPa, against 655 MPa where this steel breaks away from the welds. This is a hand formula, and wear, shaking and the weld seams are not in it.

**Lists:** [every wheel of the aileron cables](data/b3-aileron-cable-wheels.csv) and [the new parts](data/b3-wing-root-cable-parts.csv). The change adds about 0.45 kg.

**Not changed, but seen:** a few wheels of the rudder and elevator cables are smaller than 32 mm too: four of 18 mm and two of 8 mm. They turn their cables much less. An engineer should look at them as well.


## Moving parts that touched

Every joint of B3 and of B3 Plus was moved through its full travel in small steps, also flaps with stick, stick with pedals, and the tail wheel turned and pressed. At each step the depth or gap between all moving parts was measured. Some contacts came from motion that was drawn too simply, most came from the shape of a part. No check was made looser. All fixes are in both 3D models. **Nothing here has been physically tested.**

"Before" is the deepest cut found over the whole travel. "After" is the smallest gap over the whole travel. Curved parts are measured on a fine net of flat faces, so a gap can be off by a few tenths of a millimetre.

| Parts | When | Before | After | What was wrong | What changed |
|---|---|---|---|---|---|
| Flap rods and their bolts | Full flaps | 2 mm cut in the last audit | About 0.05 mm clear, as a bolt in its hole | Motion | The rod could spin freely around its own length. Now it only swings |
| Stick and the rod to the cable wheel | Full stick into a corner | 4.8 mm cut | Ball in its cup, nothing else touches | Both | The rod now really turns the wheel. It is thinner and bent below the wheel |
| Rudder arm and the forks of its cables | Full pedals | 4.0 mm cut | 0.09 mm clear, as a pin in its fork | Motion | The cables now swing with the rudder. That showed that the slack cable rubs a frame tube, so there is a plastic guide on each side, and the skin has longer slots |
| Rudder arm and tail skin | Full pedals | 0.95 mm cut | 7.0 mm clear | Part | Larger opening |
| Propeller blades and engine cover | Cruise pitch | 5 to 6 mm cut | 13.6 mm clear | Part | The blade root is slimmer. A bought propeller has to keep this gap |
| Aileron balance weights and wing tip skin | Full stick to the side | 2.5 mm cut | 2.5 mm clear | Part | The skin ends 5 mm earlier |
| Aileron push rod and aileron | Full travel | 0.5 mm cut | 0.6 mm clear | Both | The rod is now a real link between two pins. Its end is thinner, and the hole in the rear wing beam is 27 mm instead of 20 mm (0.9 mm clear) |
| Aileron push rod and wing wire | Flaps and stick | Touched | 4.7 mm clear | Part | The wire sits 7 mm higher |
| Aileron push rod and the small beam behind | Full flaps and stick | Touched once the rod moved truly | 2.5 mm clear | Part | The hole is 27 mm instead of 22 mm |
| Aileron tab rod and its bracket | Full travel | 0.15 mm cut | 0.2 mm clear | Motion | New ratios, taken from the real linkage. See the note below |
| Right pedals and frame | Full pedals | 0.8 mm cut | 1.5 mm clear | Part | Pads are 5 mm thick |
| Left pedals and brake hose | Full pedals | 0.4 mm cut | 3.3 mm clear | Part | The hose is moved |
| Pin of the aileron cable wheel and frame | Full stick to the side | 0.9 mm cut | 2.5 mm clear | Part | Shorter pin |
| Elevator arm and tailplane plate | Stick fully back | 1.3 mm cut | 2.7 mm clear | Part | A notch in the plate |
| Rudder and its lower screws | Full pedals | 0.04 mm clear | 2.5 mm clear | Part | Deeper pockets |
| Wheel arm and damper | Wheel hanging | 0.6 mm cut | 1.9 mm clear | Part | Thinner damper seat |
| Damper neck and its upper mount | Always | 1.9 mm cut | 0.6 mm clear | Part | The neck is 36 mm instead of 42 mm |
| Tail damper and tail box | Hard bump | 0.2 mm cut | 3.4 mm clear | Part | The hole is moved |
| Tail wheel fork and its lock pin | Tail wheel turned | 6.5 mm cut | 0.2 mm clear | Motion | The lock pin now pulls out before the wheel turns |
| Tail wheel and door bar | Folding | 5.8 mm cut | 0.8 mm clear | Motion | The doors open and close a little earlier |
| Winch knob and seat belt | Winding | 3.0 mm cut | 4.0 mm clear | Part | Smaller knob |
| Half wheel of the tail doors and the belly hinge | Always | 2.5 mm cut | Turns freely, as a pin in its hinge | Part | A round opening for the hinge |
| Cable wheel of the ailerons and weld seams | Always | 1.8 mm cut | 9 mm clear | Part | Two seams were drawn around the axle, inside the wheel. Nothing is welded there |
| Upper doors and body | Opening | 1.3 mm cut | 0.3 mm clear | Part | More room at the hinge eyes |
| Right seat back and stick | Folding the seat | 14 mm cut | 24 mm clear | Motion | Push the stick fully forward, and take the right grip off, before folding the seat back |

### Still touching, with the reason

| Parts | Depth | Why it stays |
|---|---|---|
| Aileron cables and outer cable wheels | 2.8 mm at 12 to 31 degrees of flaps | The cable is drawn stiff and does not follow the wheel, which slides 9 mm with the flaps. The cable path is separate work, see [the cable wheels](#the-cable-wheels-at-the-wing-root) |
| Tail wheel, turned sideways and pressed hard, and the tail doors | Up to 35 mm at full spring travel | Free up to about 50 of 84 mm of travel. Known, see [tail wheel](tail-wheel.md) |
| Door seal and door sill | 2.9 mm | Soft rubber lip that is meant to press |
| Seat back and seat belt | 1.3 mm | Soft webbing |
| Wheel arm and brake hose | 0.6 mm | Two halves of one flexible hose, clipped to the arm |
| Wheel arm, damper and tail hook with weld seams | 0.5 mm or less | The seams are drawn as rough beads. They touch as much at rest |
| Seat lock pins, door cables, door pins, door cords | 0.2 mm or less | They are held by, or slide in, the part they touch |
| Pilot figures and stick or grips | 4 to 11 mm | See point 3 above. The passenger also touches the folded seat, but nobody sits there then |
| Hinge pins of doors, trim tabs, ailerons and tail doors in their holes | 0.5 mm or less | The holes are drawn 0.1 to 0.2 mm wider than the pins. The depth comes from the flat faces of the measuring net |

### What is still drawn more simply than real

- **Aileron tab rods.** The 3D tool cannot move one more closed linkage at the same time. So the tab and its rod follow the stick and the flaps with fixed ratios. The end of the rod drifts up to 1.1 mm from its pin. On a real rod it stays on the pin.
- **Aileron cables** are drawn stiff, as said above.

### Found on the way

- **The rudder may not reach its full travel.** The levers on the pedals move the cables only 20 to 24 mm. The arm on the rudder needs about 29 mm for 28 degrees. As drawn, the rudder would turn only about 18 degrees. An engineer has to match the lengths of the levers.
- An engineer also has to check the parts that became thinner: the rod at the stick, the holes in the two rear wing beams, the damper neck, the damper seat, the pedal pads, the slots in the tail skin and the propeller root.
- The picture in the simulator still shows the older shapes. It cannot be built again from this repository alone.

## The wheels in the 3D models

The owner saw a tail wheel beside its axle, and wheels in different colors. Both are corrected. These are pictures only: no size, weight or strength changed.

- **Simulator.** The tail wheel sat 12 cm from its axle and swung round it when rolling. The aircraft had been copied into the simulator standing on the ground, tilted 0.84 degrees and with its tail spring pressed. The simulator then moved those parts a second time. Now the aircraft is level, and the tail wheel, its fork, leg, damper and doors come from the drawing again. The propeller, 22 mm off its shaft, and the dashboard, 13 to 17 mm behind its live dials, are also in place.
- **Colors.** In B3, B3 Plus and the simulator, the tail wheel now has the dark rubber of the main wheels and the silver of their hubs.
- `simulator/test.js` checks that the wheels and the propeller sit on their axles.
- Not changed: the other parts in the simulator still show the older shapes.

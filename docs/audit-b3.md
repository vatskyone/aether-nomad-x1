# The big check of B3

Portage, 26 December 2026. Every tube of the frame and every part of the drawing was checked for one question: **could somebody build it like this, and does everything have its place, its purpose and something that holds it?** This is a check of our own drawing by our own programs. It proves nothing about strength in the real world. An aircraft engineer still has to go through all of it.

## The result

- **The frame could not have been built as drawn.** The pilot and passenger seat posts had no weld at all, the fin post stood loose in the tail post, and all tubes were solid bars. This is corrected.
- **Many parts only touched their neighbour,** with no bolt or screw. They have them now.
- **A few parts were missing:** the speed probe, the parking brake, the starter relay with main fuse, a breather hose for the engine and a ground strap.
- **One tube was too weak** once its crossings were counted correctly: the floor brace behind the seats was at 105 % of its limit. It has a thicker wall now.
- **Five things stay open,** see the end of this page. The most important one: the cable wheels at the wing root are too small.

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

Some other parts are drawn as solid blocks although they are hollow: wing struts, wheel arms, engine mount and tail braces. Their weight is counted as tubes.

## Still open

1. **The cable wheels at the wing root are too small.** The aileron cables turn by 70 to 90 degrees over wheels of only 19 to 24 mm. That wears a cable out from the inside. Larger wheels do not fit beside the wing post today. My proposal: a thinner, more flexible cable on wheels of at least 32 mm, and a new path around the post. It is risk H-52, and it has to be solved before anyone builds the controls.
2. **A few parts still touch when joints move.** Most of them are solved now, and the rest are listed with a reason under [moving parts](#moving-parts-that-touched).
3. **With the stick pulled all the way back, its grip reaches 2 cm into the seated figure of the tall pilot.** A real belly gives way a little, but full stick is needed for the shortest landings. Try it in the cabin mock-up, and bend the arm of the stick if it is tight.
4. **Shaking looks worse than before.** With the crossing tubes joined, the first estimate for the bar under the parachute falls from 1,055 to 98 hours in flight, with a factor of 8 on top. Thicker bars only moved the problem to the next one. The answer can only come from [measuring the frame with the engine running](vibration.md).
5. **Weights are partly from makers and partly our own estimates.** Every bought part should go on a scale when it arrives.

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
| Aileron cables and outer cable wheels | 2.8 mm at 12 to 31 degrees of flaps | The cable is drawn stiff and does not follow the wheel, which slides 9 mm with the flaps. The cable path is separate work, see point 1 above |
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

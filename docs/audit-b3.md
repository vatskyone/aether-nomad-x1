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
2. **When joints move, a few parts still touch in the 3D model.** The flap rods meet their bolts by 2 mm at full flaps, and the rudder cables do not swing with the rudder. The model moves these parts more simply than the real ones would. The passenger figure also touches the folded seat, but nobody sits there then.
3. **With the stick pulled all the way back, its grip reaches 2 cm into the seated figure of the tall pilot.** A real belly gives way a little, but full stick is needed for the shortest landings. Try it in the cabin mock-up, and bend the arm of the stick if it is tight.
4. **Shaking looks worse than before.** With the crossing tubes joined, the first estimate for the bar under the parachute falls from 1,055 to 98 hours in flight, with a factor of 8 on top. Thicker bars only moved the problem to the next one. The answer can only come from [measuring the frame with the engine running](vibration.md).
5. **Weights are partly from makers and partly our own estimates.** Every bought part should go on a scale when it arrives.

# Version B3

Portage, version B3, 23 December 2026. It starts from [B2 in the plan](PLAN.md) and changes only what is listed here. Everything is an *estimate*. Nothing has been built, tested or checked by an engineer.

## The result

**B3 meets all its limits in about 99 cases of 100. B2 managed 41, and we want 80 before anyone cuts metal.** The automatic propeller is now part of B3. If only half of the savings below come true, it is still 92.

**The full weight is now 930 kg instead of 900.** The wing was planned for 940 kg, because of the float kit, but the first drawn spars and front strut were too weak for that. They are now replaced: see [stronger B3](stronger-b3.md), which is planned for 940 kg with the [new interior and balloon tyres](interior.md) and the [lighter wing parts](lighter-b3.md). With its [calculated steel frame](steel-frame.md) it weighs 661 kg empty and may weigh 970 kg full. Wheel legs, dampers, brakes and frame must now be drawn for at least 930 kg too. The aircraft itself does not get heavier. The 30 kg are room in case it comes out heavier than planned. The price at full weight is about 6 m more take-off run on grass and 19 m more on the hot mountain strip.

The 99 only covers performance and useful load. It says nothing about strength, handling or cost.

| Version | Empty | Full weight | Meets all limits, of 100 |
|---|---|---|---|
| B2 | 621 kg | 900 kg | 41 |
| B3 | 609 kg | 930 kg | 99 |
| B3 with a light propeller, 22 kg | 601 kg | 930 kg | 100 |
| B3 with a heavy propeller, 37 kg | 617 kg | 930 kg | 98 |
| B3, if only half of the savings work | 624 kg | 930 kg | 92 |
| B3 with 20 kg less in bags | 609 kg | 930 kg | 100 |
| B3 with a simple propeller | 590 kg | 900 kg | 77 |
| B3 with a simple propeller, at 930 kg | 590 kg | 930 kg | 29 |
| B3 at the earlier full weight of 900 kg | 609 kg | 900 kg | 89 |

| Best estimate at full weight | B2, 900 kg | B3, simple propeller, 900 kg | B3, 930 kg | Must | B3's chance |
|---|---|---|---|---|---|
| Take-off run, short grass | 148 m | 147 m | 128 m | 200 | 100 % |
| Take-off run, soft sand | 201 m | 199 m | 165 m | 300 | 100 % |
| Take-off over a 15 m obstacle, grass | 281 m | 278 m | 247 m | 330 | 100 % |
| Take-off run on a hot mountain strip | 290 m | 287 m | 245 m | 300 | 100 % |
| Climb at sea level | 4.2 m/s | 4.4 m/s | 5.2 m/s | 3 | 100 % |
| Normal cruise | 107 kt | 111 kt | 113 kt | 100 | 100 % |
| Fuel at 90 kt | 14.4 L/100 km | 13.4 L/100 km | 13.2 L/100 km | 15 | 99 % |
| Useful load | 267 kg | 298 kg | 308 kg | 235 | 100 % |
| Range with 180 kg of people and bags | 361 nm | 430 nm | 441 nm | 300 | 100 % |

The hot mountain strip, 2,000 m up and 20 °C warmer than normal, is no longer the weak point. At 900 kg the weak point was range. The extra 30 kg cure that, but only together with the automatic propeller.

## What the detailed 3D model showed

The 3D model now has the steel tube frame, wing frame, engine, fuel system, controls, brakes and 113 bolts at the main joints. Drawing them brought up five things to solve:

1. **It is probably heavier than planned.** With our guessed weight for every drawn part, only 8 kg of the 609 kg remain for the body panels. They will more likely need 25 to 35 kg. So expect about 15 to 25 kg more until real parts are weighed. At 20 kg more, B3 still meets all limits in about 94 cases of 100, and B3-X in about 78.
2. **The engine cover was too narrow, now widened.** A real O-320 is about 82 cm wide, and the first model had 74 cm. Engine and cover are redrawn: at the front cylinders the cover is now about 93 cm wide, with about 5 cm of free space beside them. It still fits inside the width of the cabin. The [cooling](cooling.md) is now calculated, and the cover changed again: larger openings and a closed air box inside.
3. **The wing tanks hold slightly under 65 L each** and need a little more depth or length.
4. **A plain bar could not fold the doors, now replaced.** Its length would have had to change by about 27 mm, not 9 as first noted. A thin cable over two wheels now folds the lower half. The loads are not checked yet.
5. **Clashes between parts, now removed in the model.** Flap and aileron rods, damper, pedals, sticks and doors were checked at rest and at the end of their travel, one by one and in several combinations. This also showed the rudder touching the elevator arm, and a rudder cable and a power cable crossing frame tubes. Those are fixed too. A stricter check then found 88 places where parts touched or overlapped by up to 5 mm, such as skin on frame tubes. They are gone as well: that check now finds no two parts sharing the same space at rest.

What changed for that: pedals travel 22 degrees each way instead of 25, with the same rudder angle. The rudder has a notch for the elevator arm. The crank of each aileron slides 9 mm with the flaps. The seated figures hold their knees further apart, as real pilots must when the stick goes fully to the side: check this in the cabin mock-up.

Not drawn yet: the link that slides the aileron cranks, the trim drive and the wiring of the lights.

## Automatic propeller

**What it does.** The pilot sets an engine speed with a third lever. The propeller then changes its blade angle by itself to hold that speed: fine for take-off, coarse for cruise, like the gears of a car. At the same weight it saves about 60 m on a hot mountain strip.

**What to buy.** A propeller moved by engine oil, with a governor on the engine, 2.03 m (80 inches) across, approved by its maker for this exact engine.

| Candidate | Weight | What we know |
|---|---|---|
| MT, three blades, wood core with composite skin | [27 kg](https://docs.google.com/document/d/1URyL2PCZB0wGfmRjFnM0Iks8Va-zV1fc/export?format=pdf) at 1.93 m | **First choice to ask.** Need a written weight, price and ground clearance for 2.03 m |
| Hartzell, metal | up to [43 kg](https://hartzellprop.com/wp-content/uploads/Feb.-2021-Complete-TP-Catalog.pdf) for one three-blade model with steel hub | Tough and easy to service, but look for a lighter two-blade one |
| Whirl Wind, two blades, 2.03 m | [20](https://whirlwindpropellers.com/aircraft/stol-constant-speed/) to [21 kg](https://www.whirlwindaviation.com/props/200400ACseries.asp) | Lightest, but the original maker [closed](https://whirlwindpropellers.com/aircraft/284-stol-constant-speed-seried/). Not without proof of support |
| Electric ones, no oil needed | not found | Only if the engine cannot take an oil-driven one. [Slower to react](https://www.kitplanes.com/constant-speed-props/) |

> **Newer:** the [stronger B3](stronger-b3.md) plans for 22 kg, with a two-blade MT propeller of 2.03 m.

**B3 plans for 29 kg with governor, oil line and control,** instead of 12 kg for the simple one. That is heavier than first assumed. Buy nothing that brings the total above 37 kg: the calculation ends there. **With the simple propeller, 930 kg is too much:** the hot mountain run gets too long and only 29 cases of 100 pass. If we ever go back to it, the full weight goes back to 900 kg.

**It changes which engine to buy.** Not every used O-320 can take one. [Lycoming's instruction](https://www.lycoming.com/sites/default/files/attachments/Conversion%2520from%2520Constant%2520Speed%2520to%2520Fixed%2520Pitch%2520Propeller%2520and%2520Vice%2520Versa.pdf) says some crankshafts can never be converted. Before paying for an engine:

1. Get the full model name and serial number, and check them with Lycoming. The O-320-D1A is on its list. The [E2D](https://www.lycoming.com/sites/default/files/attachments/O-320-E2D%2520%2526-E3D%2520Parts%2520Catalog%2520PC-203-6.pdf) is made without provision for such a propeller: avoid it.
2. See the drive for the governor and the oil passage to the front bearing.
3. Have the inside front of the crankshaft looked at for rust and machining.
4. Ask the propeller maker in writing about this engine, its pistons and its ignition. Some combinations have forbidden engine speeds because of vibration, see [shaking](vibration.md).

**Balance.** The weight sits at the very nose. In the first plan the 4 kg battery moved behind the cabin: the smallest stability margin is 10 % there. **Newer:** with the lead in the tail it is the other way round, so a lighter battery now sits behind the firewall. The smallest margin of the aircraft as drawn is 7.5 % ([handling](handling.md)).

**Money.** The propeller costs about 9,000 to 18,000 dollars more than the simple one, most likely 12,000. [Governors](https://aircraftspruce.com/catalog/appages/pcu5000governors1.php) alone cost about 3,100 to 6,100. With 15 % for surprises, the normal build rises from about 124,000 to about 138,000 dollars, and the thrifty one from 92,000 to about 102,000. **That is just above the target of 100,000.** Dropping back to the simple one stays possible until the engine is bought.

**What can go wrong.** If oil pressure is lost, this kind of propeller normally goes to fine pitch and the engine can overspeed: pull the power back, slow down, land. It also needs an overhaul every few years, even when it flies little.

## Where the weight goes

Each line is a guess until the part is drawn and weighed. The heavier parts are counted too. With the 8 % margin the net saving is 30 kg.

| Change | Weight |
|---|---|
| Light starter and alternator, no vacuum pump | -5 kg |
| LiFePO4 battery instead of lead | -6 kg |
| Seats of cloth on a tube frame | -5 kg |
| Slim tail behind the cabin: about 3.5 m2 less skin, shorter tubes | -5 kg |
| Fabric instead of panels on that tail | -4 kg |
| One screen and one spare instrument, few wires | -4 kg |
| Lightest 29-inch tyres, aluminium hubs | -6 kg |
| Foam sandwich floor | -3 kg |
| Thin paint, no filler | -2 kg |
| Two-part doors and a stronger door frame | +5 kg |
| Leg and damper covers | +3 kg |
| Larger fin and rudder | +3 kg |
| Tail wheel cover, strut end covers | +1 kg |

Lighter starters and batteries exist: one [starter comparison](https://aviationconsumer.com/maintenance/lightweight-starters-sky-tec-covers-the-map/) reports several pounds saved. No good weight was found for the lightest tyres, so that line is the least certain.

## Where the drag goes

The drag area falls from 0.75 to 0.67 m². That is close to a Carbon Cub, so it is ambitious for a wider cabin.

| Change | Drag, in 1/1000 m² |
|---|---|
| Smooth covers on wheel arms and dampers | -30 |
| Better air path through the engine cover | -14 |
| Flush windows, smooth panel joints | -10 |
| Covers where struts meet wing and body | -8 |
| Sealed gaps at flaps, ailerons and tail | -8 |
| Cover over the folded tail wheel | -3 |
| Slim tail: less surface, minus a little for the step behind the cabin | -10 |
| Door hinges and seams | +3 |
| Larger fin | +4 |

## Shape

The cabin now ends behind the wing, and the tail behind it is slim. The sleeping floor of 2.10 m still fits. The look is dark angular lower panels with a thin red line, light upper panels, dark wing nose with red bands, and a dark fin with a red rudder.

**The fin had to grow.** Checking how strongly the aircraft points itself into the wind showed that B2's fin was too small. Per radian, by the same simple method: Cessna 172 0.050, B2 0.025, B3 0.061, B3 on floats 0.047. The aim is 0.050. The fin and rudder grow from 1.7 to 2.4 m². On floats a small extra fin of about 0.1 m² under the tail is needed, which is [common on floatplanes](https://www.kitplanes.com/design-process-strakes-and-ventral-fins/).

**Balance on floats works on paper.** The smallest stability margin falls from 10.1 to 7.6 %, and we want at least 5.

## Wing section

**NACA 4415.** In the old tunnel tests ([NACA report 824](https://ntrs.nasa.gov/citations/19930090976)) it lifts slightly less than the 23015, 1.42 against 1.50. But it loses lift gently past the stall, while the 23015 drops suddenly to about 1.0. It also suffers less from a rough or dirty surface. The price is more twisting of the wing, which the struts and the tail have to carry. The [Bearhawk Patrol](https://www.aopa.org/news-and-media/all-news/2021/november/pilot/capable-homebuilt-performer) uses another section, by Riblett. The engineer should compare the two.

## Two-part doors

The upper window part and the lower part both fold up under the wing. In the 3D model it works, with these conditions:

- **The split sits 6 cm below the window line.** Split exactly at the line, the lower part is about 16 cm too long and pokes into the cabin at head height.
- **Both parts must move together,** through a link. If the upper part goes first, the hanging lower one passes the rear strut with about 1 mm to spare. If the lower part swings out first, it hits the strut.
- **Smallest gaps while moving:** 68 mm to the struts, 47 mm to the wing, about 26 mm to the taller pilot's elbow.
- **The opening** is about 0.75 m wide and 1.0 m high, with the sill 0.71 to 0.88 m above the ground. A step is needed.
- **Getting out is tight for the legs.** A tall person's knee needs about 0.60 m to swing round and has 0.47 m, so one leg goes out at a time. The mock-up must show whether that is acceptable.

Doors that open upward are common on bush planes, usually with the [lower part folding down](https://avweb.com/insider/blow-your-own-doors-off/). Builders do report [conflicts between doors and struts](https://bearhawkforums.com/forum/bearhawk-4-place-quickbuild/25309-door-lift-strut-interface?p=25413).

**Not solved:** latches, the link, holding the doors up in gusts and propeller wash, and getting out when the aircraft lies on its back. With a high wing, a door that opens upward may then be blocked by the ground. Each door needs hinge pins that can be pulled from inside, or another way out. **This has to be solved before the doors are accepted.** If it cannot be, B3 goes back to a lower part that folds down.

The door openings also cut the side tubes of the steel cage. A sill tube and a brace on each side replace them for now. An engineer has to check that.

## Tail wheel cover

Two small doors close under the folded wheel, and a closed box is meant to keep mud out of the body. Springs open the doors. The rising wheel lifts a bar, and two cords pull the doors shut. With the wheel down the box is open below and will need cleaning. The wheel itself, with its spring and locks, has [its own page](tail-wheel.md).

## Flight simulator

The folder [`simulator`](../simulator) holds a small flight simulator that runs in a browser: open `index.html`. It has every version of the aircraft.

**The land.** A real place: 20 by 20 miles in the Coast Mountains of British Columbia, with 51.623674 N, 124.970856 W in the middle. The lowest ground is at 715 m and the highest point near 3,060 m. Beyond the border the land repeats as a mirror image.

| What | Where it comes from | How exact |
|---|---|---|
| Heights | [Copernicus DEM GLO-30](https://dataspace.copernicus.eu), © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA; all rights reserved | one point every 30 m |
| Colours of the ground, growth and dampness | modified Copernicus Sentinel-2 photos, 2019 to 2022, from before a later forest fire | one point every 10 m |
| Forest, ice, lakes | © [ESA WorldCover](https://esa-worldcover.org) project 2021, contains modified Copernicus Sentinel data (2021) processed by the ESA WorldCover consortium, CC BY 4.0 | one point every 10 m |
| The homestead in the main valley | an air photo shown by the owner, used only to read positions, sizes and roof colours | about 3 m |
| The farms in the north-east, and their tracks | the same Sentinel-2 photos | about 10 m |
| Pictures of the pine trees and the dead trees | the project owner's own pictures | no particular place |
| Photos of ground, rock and sky; scanned meadow plants | [Poly Haven](https://polyhaven.com), public domain (CC0) | not from this place |

Invented: the 12 landing strips, one hangar, the walls and heights of the houses, the depth of the water, the bottom and the banks of the lakes, the smaller bends of the rivers and the short pieces that join them, and each single tree, flower and stone. They are placed by rules from the data above. `make_bc.py`, `make_trees_photo.py` and `make_meadow.py` build the data files.

**Trees and plants.** The trees are the owner's own pictures: six living conifers and four dead ones, each prepared for four viewing heights, on planes that turn with the view. About one tree in forty is dead, with a few clusters. Between the trees grow willow, red huckleberry, salal, golden and grey shrubs, young firs and ferns; each kind keeps together in patches. (`make_trees.py` builds the earlier trees from a free 3D scan of a fir.) Forest further than 850 m is drawn in groups of trees. Grass, flowers and bushes are pictures on two crossed planes. Trees and houses can be hit; bushes, stones and fallen trunks can not.

**Water.** Every stream runs downhill into a lake or the next river, and the ripples follow it. The way was worked out from the heights (`flow.c`). Rivers wind more than on the satellite picture; this is for the look and is not measured. Lakes are clear, with silt, gravel, mud, rock and water plants on the bottom. They get deep towards the middle, up to 40 m, so the colour goes from clear at the shore to dark blue. The wind raises waves. The floats of [B3-S](version-b3s.md) leave a wake that spreads and foam that fades, throw spray when they plough or turn, and splash at touch-down, more so the harder they hit. Banks have cobbles, gravel, damp sand, mud, driftwood and reeds.

**The strips.** Five lie in the valleys: a meadow, a river fan, a gravel strip above the upper lake, a soft wet meadow and an old logging field. One is a clearing in the forest. Six are high, from 2,090 to 2,380 m, one of them on snow. On sloping strips you land uphill and take off downhill.

**Time and weather.** Any time of day, with sun, moon and stars. Six kinds of clouds with real depth that you can fly through: mixed, small heaps, high towers, flat layer, rain clouds and thunderstorms with a spread-out top. Thunderstorms have lightning of five kinds: light hidden in the cloud, small sparks that end in the air, usual bolts to the ground, huge ones with many arms, and long ones that spread across the sky. Each has its own random shape. Thunder arrives later, three seconds for every kilometre. Lightning never comes nearer than 900 m to the aircraft, there are never more than two flashes in a second, and it can be switched off. There is no hail and no strong up and down wind. Automatic exposure darkens the picture a little towards the sun and brightens it a little in the shade, so the bright sky and the sun on the lakes keep their detail. Light falls in shafts through gaps in the clouds. High clouds and the Milky Way come from sky photos. Wind, gusts, rain from drizzle to a thunderstorm downpour (more rain: bigger and faster drops, darker light, shorter view, wet ground), falling snow, snow on the ground that takes the marks of the wheels, blizzard, fog, heat and altitude. Time can run up to 16 times faster in the air; it returns to normal near the ground. The headlight switch works the wing lamps, the light bar and the belly light.

**The aircraft.** B3 is the detailed 3D model with the lighter parts, with the calculated steel frame, reduced to about 143,000 triangles by `make_b3.py`, floats included. B3 Plus uses the same shape, as it is the same kit, and B3-S adds the floats. In the cabin, the dials, the flight screen, the map and the spare horizon show the real state of the flight. Stick, pedals, throttle and flap lever move. Version B2 is still a simple sketch.

**On the water.** B3-S starts on one of two lakes. Each float is cut into 11 slices that feel the depth and speed of the water, so the aircraft ploughs, climbs onto its step, skims and lifts off. The water rudders steer at low speed and are pulled up for take-off. A hard touch-down breaks the floats. Waves from the wind only shake the aircraft a little; big waves are not a danger yet, although they would be in reality.

**The physics.** The wing works in six sections, so one side can stall first. The propeller pulls to the left at full power. Air rises in front of a hill and sinks behind it. Wheels feel the slope. Trees and houses can be hit. Load limits differ by version: 4.3 g for B3 and B3-S, 4.0 g for B3 Plus.

**The screen.** Flight figures at the bottom left, slim levers at the bottom right, and a row of icons at the top that fades away. The Esc key opens the menu and stops the flight. A Look page works like a camera and a film lab: contrast, colours, lens, sun flare, movement blur and more, with seven ready-made looks.

**How the picture is made.** Each picture is joined with the ones before it, which smooths edges and fine leaves. Movement blur follows the path of every point, and the aircraft moves with itself. The camera follows on a soft spring and the aircraft is shown between two steps of the flight calculation, so nothing shakes. Trees throw shadows up to 600 m away. The Ultra setting carries them to 2,200 m, draws single trees up to 6.5 km, more plants and finer clouds. It needs a strong graphics chip and more memory, and Automatic never chooses it.

**Speed of the picture.** The simulator aims for 60 pictures a second. It watches how long the graphics chip works and lowers the sharpness a little before pictures come late. The previous version sometimes fell to 30 to 40 a second on the owner's computer. The owner then saw 70 to 80 a second at times with the version before this one. This version draws the land with 80 % of the points each way and rebuilds the full sharpness from several pictures in a row. Without a graphics card, at Medium detail, one picture takes as long as before over the meadow, 13 % longer in the cabin, 19 % longer low over the forest and 32 % longer high up, where the clouds and light shafts fill the view. On the owner's computer it runs smoothly; the exact number of pictures a second is not noted yet.

**How far to trust it.** A test pilot in the code flies each version. Take-off runs agree with this model within 15 to 25 %, climb within 5 %, landing runs within 30 % and speed within 3 %. The same pilot takes off and lands B3 on all 13 strips, and `test-water.js` does it with B3-S on both lakes, also with wind, hard touch-downs and turns. `test-land.js` checks that the lakes are flat. How it turns, bounces and reacts to gusts is a simplified guess. It is for comparing versions, not for flight training.

The needle of the speed dial shows the push of the air; the number marked "true" is the true speed, which the plan quotes. At 2,440 m, 112 kt true reads about 100 on the needle.

**Sound.** Weather, water, wheels and animals are 69 cut recordings that are free to reuse; [the list says who made them](../simulator/sounds.md). Engine, propeller, stall horn and brake squeal are calculated. The wind follows the gusts that push the aircraft and sounds different in the forest, on open ground and in the closed cabin. Rain drums on the skin and the windscreen, harder with speed. Each ground has its own rolling sound, and the brakes rub, squeal and creak. Streams and lakes are heard where they are. Twenty-one kinds of animals call from their own places, by hour, height, weather and snow; loons, geese and the eagle call from the animals you can see. Loudness was checked by measuring recorded test scenes, not by ear. The animals were recorded in parks of the United States, where the same kinds live. The tab "Sound" in the menu has a slider for each of twelve kinds of sound, with a button to listen to it.

## What B3 still needs

1. **The detailed 3D model:** every part drawn precisely and joined as in reality, with bolts, joints, steel frame, wing frame, engine, fuel tanks and reserve, pipes and cables. The paint closer to the reference picture, with better materials and light.
1. The cabin mock-up, now with the two-part doors.
2. A way out when upside down.
3. An engineer's look at the cage around the doors.
4. Real weights for propeller, tyres, seats and starter.
5. An airflow view of the cabin's rear end, where the slim tail begins.

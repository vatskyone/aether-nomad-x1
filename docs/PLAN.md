# Portage: the plan

Version 5, 23 December 2026. **The current design is [version B3](version-b3.md)**: lighter, cleaner, a slim tail, two-part doors. With its automatic propeller it meets all limits in about 99 cases of 100, at a full weight of 930 kg, for about 14,000 dollars more than the costs in section 11. Sections 1 to 8 below still describe B2, which B3 starts from.

**Newest step:** [harder landings, new controls and a turbo kit](landing-controls-turbo.md). The wheels stand lower and take 5.5 m/s. Each seat has its own stick, and the flap handle has three steps. All of it is drawn in B3 and B3 Plus. [More G and longer wing tips](next-round.md) are studied but not drawn. Before that came [the big check of the B3 drawing](audit-b3.md), tube by tube and part by part. The frame could not have been built as drawn. It is redrawn with real tubes and all its welds, and there is a cut list now. The cable wheels at the wing root were too small and are redrawn with 36 mm. Before that came [bought wheels and parachute](lighter-b3.md#bought-wheels-and-parachute) in place of guessed ones. They save about 11 kg, so B3 now meets the limits in about 99 of 100 cases. Before that came [shaking from engine and propeller](vibration.md). The first engine rubbers were far too small and the exhaust would have cracked. Both are redrawn. The frame still has to be measured with the engine running, and one range of engine speeds on the ground is for passing through only. Before that came [the strength of the small locks](locks.md). The first lock of the seat back was far too weak and the door pins could bend. Both are redrawn, and the tabs on the ailerons got a tighter hinge. Before that came [engine cooling](cooling.md). The first engine cover would have let the engine get far too hot. It is redrawn with a closed air box and a cooling flap. Tabs on the ailerons, spring pins on the doors, a lock for the folding seat back and side fins for the float kit are drawn too. Before that came the study of [how it handles, and whether it could shake itself apart](handling.md). Wing, tail and aileron cables were too soft in the first drawing. They are changed now, and there is a proposal for a second way out when the aircraft lies on its back. Before that came [a first estimate of which seams crack first](fatigue.md), after about how many landings, and where to look. The axle and 117 seams were then drawn anew to last longer. Before that [every weld and bolt was calculated](joints.md). Several were too weak and are now stronger, and the two tubes in front of the windscreen are gone. Before that [the tail wheel got a spring, a lock and a lock pin](tail-wheel.md). Before that [the steel frame was calculated](steel-frame.md). It was much too thin before. B3 is now 662 kg empty at 980 kg full weight and meets all limits in about 95 cases of 100. Before that came [lighter wing beams with carbon rods, aluminium struts and lighter doors](lighter-b3.md). Slats were studied and are not recommended.

**The step before:** a full [interior, balloon tyres, foot steps, one central stick and an internet antenna](interior.md). They added 27 kg. The likely cost is now about 164,000 dollars with the lighter wing, or about 116,000 in a thrifty build. These replace the older figures on this page.

**Now:** the [stronger B3](stronger-b3.md) is drawn as the base model, with new spars, struts and suspension. B3 Plus is drawn from the same kit, with bigger tanks. **Next step, proposed:** have an engineer check the wing and the landing gear, and break test pieces.

New in version 4: a land aircraft first, with the propeller in front and a high wing. Floats become a kit that bolts on later. The earlier amphibian, B1, is [archived](archive/plan-b1-amphibian.md).

Portage, earlier called X1, is the working name of a private, home-built aircraft for two people and their camping gear. It has to be tough and reliable first, efficient second, and fast last.

> **Status: concept.** Nothing here has been built or tested, and no drawing here is fit to build from. Performance figures are *estimates* from the model in [`analysis/`](../analysis). The plan was drafted with an AI assistant and has not been checked by an aircraft engineer. That check is part of the plan.

## 1. The short answer

**Going land-first solves most of B1's problems.** Without a boat hull, the aircraft is simpler, cheaper and has power to spare. This new version is called B2.

| | B1, amphibian | B2, land first |
|---|---|---|
| Full weight | 980 kg | 900 kg |
| Take-off run, short grass | 188 m | 148 m |
| Take-off run, soft sand | 308 m | 202 m |
| Climb at sea level | 3.1 m/s | 4.2 m/s |
| Fuel at 90 kt | 14.1 L/100 km | 14.4 L/100 km |
| Range with 45 minutes of reserve | 266 nm | 359 nm |
| Cost to build, thrifty | about 148,000 dollars | about 92,000 dollars |
| Meets all its limits | about 5 cases in 100 | about 39 cases in 100 |

The two columns do not carry the same load. B1 was planned for 220 kg of people and bags, B2 for 180 kg. B2 also has to pass three extra limits: two for mountain strips and one for cruise speed.

**It is not solid enough yet.** 39 in 100 is far better than 5, but we want at least 80 before anyone cuts metal. Section 4 shows a believable way there.

**Fuel did not improve.** B2 carries a big fixed pair of soft tyres and an older type of engine. An early version of this model promised 11.5 L/100 km. We then checked it against the real speeds of the Husky, Carbon Cub and Super Cub, found about 25 % too little drag, and corrected it.

**An honest comparison.** A [Bearhawk Patrol](https://www.bearhawkaircraft.com/bearhawk-patrol-bushplane), which can be built from plans, already does much of this job. X1 only makes sense if you want your own design, two seats side by side, a flat bed and more wheel travel. Its published figures are a good yardstick: if X1 comes out clearly worse, we should learn why. The comparison is in [B3 Plus](version-b3-plus.md).

## 2. What it looks like

![Three-view sketch of B2](figures/b2-three-view.svg)

- **High wing with V-shaped struts,** the same width from root to tip, so all ribs are alike.
- **Propeller in front, engine under a simple cover.** Easy to cool, easy to reach, and proven on every aircraft you gave as an example.
- **Body made of flat, angular panels.** This is X1's own look, and it is also the easier way to build: flat panels need no moulds.
- **Big fixed main wheels** of 74 cm on long swinging arms with dampers, like a 4x4.
- **Small tail wheel that folds away in flight.** It adds about 6 kg with its [spring, lock and lock pin](tail-wheel.md) and saves about 1 % of fuel. If it ever stays up, a skid under the tail takes the landing.
- **Strong points under the body** that are the same for wheels, skis and floats.

| Size | | Weight when empty | |
|---|---|---|---|
| Span, length | 11.8 m, 7.2 m | Engine, installed | 157 kg |
| Wing area | 18.0 m² | Wing and struts | 121 kg |
| Cabin inside | 1.09 m wide | Body | 77 kg |
| Main tyres | 74 cm across, 28 cm wide | Wheels, arms, dampers | 61 kg |
| Propeller | 2.03 m | Seats, doors, windows, floor | 45 kg |
| Propeller above the ground | 32 cm with the tail up | Parachute | 33 kg |
| Fuel | 130 L, in the wings | Tail, controls, electrics, propeller, other | 102 kg |
| | | Extra strength and folding tail wheel | 25 kg |
| | | **Total, with an 8 % margin** | **621 kg** |

**The cabin is planned for people from 1.60 to 2.00 m.** A 2.00 m pilot keeps about 12 cm above the head with the seat back leaning 15 degrees. The shorter person needs a 10 cm cushion and pedals or a seat that move by about 24 cm. With the seats folded, the floor is 2.10 m long. The mock-up has to prove all of this.

**Balance works on paper.** From a 50 kg pilot alone to two people with bags, the stability margin stays between 8 and 15 %. We want at least 5 %. No ballast is needed.

## 3. What it should do

| What | Best estimate | Likely range (8 times in 10) | Must | Goal | Chance to meet must / goal |
|---|---|---|---|---|---|
| Slowest flying speed, landing flap | 37 kt | 36 to 38 | 45 | 38 | 100 % / 99 % |
| Take-off run, short grass | 148 m | 138 to 159 | 200 | 150 | 100 % / 59 % |
| Take-off run, rough dirt track | 150 m | 139 to 161 | 200 | 150 | 100 % / 52 % |
| Take-off run, soft sand | 202 m | 181 to 228 | 300 | 250 | 100 % / 99 % |
| Take-off over a 15 m obstacle, grass | 281 m | 263 to 301 | 330 | 280 | 100 % / 46 % |
| Take-off run on a hot mountain strip | 290 m | 269 to 314 | 300 | 220 | 72 % / 0 % |
| Climb at sea level | 4.2 m/s | 3.9 to 4.7 | 3 | 4 | 100 % / 80 % |
| Climb on a hot day at 2,000 m | 2.5 m/s | 2.2 to 2.8 | 2 | 3 | 99 % / 1 % |
| Normal cruise | 107 kt | 103 to 111 | 100 | 108 | 100 % / 40 % |
| Fuel at 90 kt | 14.4 L/100 km | 13.4 to 15.5 | 15 | 13 | 75 % / 3 % |
| Useful load (people, bags, fuel) | 266 kg | 233 to 291 | 235 | 260 | 88 % / 60 % |
| Range with 180 kg of people and bags | 359 nm | 191 to 421 | 300 | 400 | 67 % / 24 % |

All at full weight, no wind, sea level unless stated. The hot mountain strip is 2,000 m up and 20 °C warmer than normal, which is a summer afternoon in Colorado or Arizona. Normal cruise is 75 % power at 2,440 m.

**You asked for 107 to 110 kt.** B2 reaches about 107, and cleaner legs could give 111. Flying slower pays: about 14 L/100 km at 90 kt against 17.6 at 110. At 108 kt the range is about 315 nm.

**Light, it is a real short-field aircraft.** One 90 kg pilot with 30 litres needs about 95 m of grass.

**Landing needs more room than take-off:** about 390 m from a height of 15 m on grass, of which about 145 m on the ground.

**The highest strips need care.** At 3,000 m on a hot day, the full-weight run grows to about 380 m, and 730 m to clear a 15 m obstacle. Go light, go early in the morning, or do not go.

## 4. How it becomes solid

These are the changes with the best effect, calculated one by one and together:

| Change to B2 | Meets all limits, of 100 |
|---|---|
| None | 41 |
| 25 kg heavier | 20 |
| Automatic propeller | 49 |
| 20 kg less in bags | 51 |
| 25 kg lighter | 54 |
| 10 % less drag | 60 |
| 10 % less drag and 25 kg lighter | 75 |
| The same, 20 kg less in bags and an automatic propeller | 98 |

The first line differs a little from section 1 because this table uses fewer random cases.

1. **Clean up the drag.** Smooth covers on the legs and strut ends, a well-shaped engine cover, sealed gaps. This costs little and adds no moving parts. It is the first job of the design phase.
2. **Watch every kilogram.** The 20 kg we added for toughness stays. The savings must come from everything else.
3. **Use an automatic propeller.** Decided for [version B3](version-b3.md). It shortens the hot mountain run from about 290 to 230 m, but it costs more and needs more care.
4. **Then follow your order:** first fewer bags, then less range, and the wheels last.

**Folding the big wheels is not worth it.** It would save about 11 % of the fuel at the same weight and add 7 kt. But its 32 kg come straight out of the fuel you can carry, so the range falls from about 360 to 230 nm. It also adds the mechanism most likely to jam in mud.

## 5. Tough: what that means in numbers

- **Wing and struts for 3.8 times the full weight,** plus the usual safety factor of 1.5. In a load test each wing would hold about 2,300 kg of sandbags.
- **Seats, engine mount and baggage floor for more, about 5 times.** Flying light at 110 kt, a strong gust can load the aircraft to about 4.7 times its weight. The wing can take that, because the aircraft is light. The parts that carry a fixed weight must be stronger. In rough air the pilot slows down to 88 kt.
- **Each strut pair pulls with about 40 kN,** the weight of 4 tonnes, at the breaking limit. The bolts and fittings matter more than the tubes.
- **Hard landings at 3.2 m/s** with no more than three times the normal load on each wheel, checked with a drop test.
- **Welded steel cage around the people.** It protects them, carries wing, engine and wheels, and can be repaired by any good welder.
- **Everything a stone can hit is cheap to replace:** belly plates, tail skid, tyre and brake covers.

These are hand calculations. An engineer has to redo them before anything is built.

## 6. How to build it

| Part | Proposal | Why |
|---|---|---|
| Cabin and rear body | Welded steel tubes, cut and notched by machine | Strong, repairable, proven on almost every bush plane. You tack it together, a certified welder finishes. |
| Body panels | Flat foam and fibreglass panels, removable | No moulds, and the same craft as making surfboards. Easy to inspect behind. |
| Wing and tail | Wooden spars and ribs, plywood or fibreglass nose, fabric cover | Proven, light, and made with ordinary woodworking tools |
| Controls | Cables and rods, bought fittings | Simple to check |
| Engine cover, wing tips, fairings, floats | Foam and fibreglass | Same tools as the panels |

**A warning about wood and glue.** The wing beam is the one part where a hidden mistake kills. It needs approved wood, approved glue, a test piece from every batch, and a load test.

## 7. Engine

| Engine | Full weight | Grass | Hot mountain strip | L/100 km | Price | Verdict |
|---|---|---|---|---|---|---|
| Rotax 912 ULS, 100 hp | 726 kg | 192 m | 406 m | 11.1 | about 18,000 | Lightest and cheapest to run, but too weak in the mountains and on floats |
| Rotax 914, 115 hp, turbo | 756 kg | 176 m | 253 m | 11.5 | about 38,000 | Good in the mountains, short of power near the sea |
| **Used Lycoming O-320, 160 hp** | **851 kg** | **147 m** | **284 m** | **13.5** | **14,000 to 20,000** | **Proposed: simple, proven, repairable anywhere in the US** |
| Used Lycoming O-360, 180 hp | 895 kg | 140 m | 268 m | 14.3 | about 25,000 | More pull, but the extra weight and fuel buy little |
| Rotax 915 iS, 141 hp, turbo | 800 kg | 153 m | 218 m | 12.3 | about 50,000 | Technically the best. It costs about 34,000 more. |

Here each aircraft is resized for its engine, always with a simple propeller, so B2 itself differs a little.

**Why the old Lycoming, if efficiency matters?** Because reliability and price come first. It has no gearbox, turbo or cooling water. Its ignition does not need the aircraft's battery. The Rotax 915 iS would save about 9 % of fuel, and at 100 hours a year it would take decades to pay for itself. Modern ignition on one of the two sides and careful mixture control can win back part of that.

**The used engine is also the biggest gamble.** Asking prices found in 2026 run from [14,000 dollars](https://www.barnstormers.com/category-18237-Engines---Piston--Avco-Lycoming.html) to [44,000](https://www.trade-a-plane.com/search?category_level1=Piston+Engine&make=LYCOMING&model_group=LYCOMING+O-320+SERIES&s-type=engine) for this family. Buy one from a flying aircraft, with full papers and an inspection inside the cylinders.

## 8. Floats and skis as kits

Float kits for this size exist, and one of them could also be home-made in foam and fibreglass, like a small boat.

| Kit | Empty | Useful load | Take-off run on water | Cost |
|---|---|---|---|---|
| Home-made straight floats | 670 kg | 270 kg | 215 to 290 m | about 10,000 |
| Bought floats with small wheels | 710 kg | 230 kg | 215 to 295 m | about 30,000 |
| Either one, with an automatic propeller | 11 kg more | 11 kg less | 155 to 195 m | about 10,000 more |

- The structure is planned for the float loads from the start. Full weight on floats is now 980 kg, as on wheels.
- Each float needs a volume of about 850 litres. That gives the [80 % reserve](http://www.pilotfriend.com/FARS/7/Sec.%2023.751.htm) and four watertight compartments of the old US rule for certified aircraft.
- **High lakes need the automatic propeller.** At 1,500 m on a hot day, the simple one may not get off a normal lake at all.
- Floats sit lower at the back and reach further forward, so they change the balance and the stability. They may need a small extra fin. A first calculation is in [version B3](version-b3.md).
- **Newer than this table: the study of [B3-S](version-b3s.md)**, B3 with its automatic propeller on straight floats.
- In the United States, fitting floats counts as a major change. Expect [at least 5 hours of new test flights](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_90-89C.pdf).
- Skis use the same strong points and come after the first winter of flying.

## 9. Jets, rockets, nitrous, batteries

You asked to look at these again for a lighter aircraft. Runs in metres:

| Help | Added | Grass, full | Grass, light | Hot mountain strip, full | Holds height if the engine stops? |
|---|---|---|---|---|---|
| None | | 144 | 93 | 281 | no |
| Automatic propeller | 11 kg | 121 | 79 | 229 | no |
| Nitrous oxide | 14 kg | 124 | 82 | 231 | no |
| Two small jets | 32 kg | 107 | 74 | 174 | just, when light and low |
| Two rockets, 12 seconds | 47 kg | 84 | 60 | 125 | for 12 seconds |
| Two electric propellers | 100 kg | 120 | 83 | 200 | barely, when light, for a few minutes |

- **The automatic propeller does the same as nitrous,** on every take-off, without a bottle to refill and without extra strain on the engine.
- **Small jets are now the interesting one.** They shorten the mountain run by more than 100 m and could stretch a glide. Against them: hot exhaust near dry grass, a second kind of fuel, about half a minute or more to start, and no approval yet. Leave room for strong points and decide after two years of flying.
- **Rockets stay out.** Fire risk, no way to stop them, and no approval path that we found.
- **Battery flight is still too short:** a 200 kg pack gives about 37 minutes, or 46 nm.
- **For safety, the parachute does more** than any of these, at 33 kg.

## 10. Rules

This is research and not legal advice. More in the [regulatory study](research/regulatory-paths.md).

- **United States:** register it as an amateur-built experimental aircraft. You must build more than half of it yourself. Keep a photo log from the first day, because it is your proof.
- **Canada:** US amateur-built aircraft can use a [standard permission](https://tc.canada.ca/en/aviation/aircraft-airworthiness/recreational-aircraft-airworthiness/standardised-validation-special-airworthiness-certificate-experimental-purpose-operating-united-states-registered-amateur-built-aircraft-canadian-airspace). Liability insurance is required.
- **Bahamas:** a similar [standard permission](https://www.aopa.org/Flight-Planning/Bahamas) exists. Other Caribbean islands have to be asked one by one. In 2021, [Mexico did not allow](https://aopa.org/news-and-media/all-news/2021/february/18/mexico-urged-to-reverse-prohibition-on-experimental-aircraft) such aircraft.
- **Over the sea without floats,** an engine failure means a ditching with fixed wheels, which can flip the aircraft. Life vests worn, a raft within reach, short crossings, and height.

## 11. Money

**A thrifty build costs about 92,000 dollars, a normal one about 124,000.** Both include 15 % for surprises. When prices are varied at random, the middle result is 140,000. These are our estimates, not quotes. Tools you already own and your own hours are not counted.

- **The project target of 50,000 to 100,000 fits the thrifty version only.** 50,000 is not enough for a complete aircraft. It covers the design, the tests, the body and the wings.
- **Spend in stages:** wood, tubes and tests first, engine and instruments last. If the project stops early, little is lost.
- **Leaving out the parachute saves about 15,000.** We advise against it for a new design, at least until the test flights are done.
- **The float kit comes on top.**
- **Flying costs about 112 dollars per hour** at 100 hours a year, with your own maintenance, and 154 at 50 hours.

## 12. The phases

There is no rush, so each phase ends with proof and not with a date.

| Phase | What you do | Spend, about | Go on only if |
|---|---|---|---|
| 0. Agree | Settle the layout, limits and look. Find an engineer. | under 1,000 | you like B2, and an engineer agrees to read it |
| 1. Prove | Cabin mock-up. Glue and panel samples. Quarter-scale flying model. Fly in a Cub, Zenith or Bearhawk. | 2,000 to 5,000 | both people fit and can sleep, the model flies well at every balance, at least 80 cases in 100 meet all limits |
| 2. Design | Full 3D model, airflow study, loads, drawings, weight list | 8,000 to 25,000 | the engineer signs a written review |
| 3. Test the risky parts | One wing beam loaded to its limit. One wheel arm dropped and driven over blocks. The tail wheel folded 500 times. | 8,000 to 15,000 | every part passes and weighs what was planned |
| 4. Build | Body, wings, tail, systems, then engine and instruments | the rest | inspections passed, wing load test passed, weighed |
| 5. Fly | Taxi, first flight, 40 hours of tests, then rough ground | 5,000 | measured numbers replace every estimate |

Our estimate is 4,000 to 6,000 hours of work for an original design. That is 4 to 6 years at 20 hours a week.

**Rule that overrides the others:** no person flies in anything whose strength, balance and stability have not been checked by a qualified aircraft engineer.

## 13. Next steps

1. **Done: B2's layout is agreed.**
2. **Done on paper: [version B3](version-b3.md).** Less drag, 30 kg saved, balance on floats, wing section, doors, slim tail.
3. **Build the cabin mock-up** from scrap wood: inside 1.09 m wide, 1.29 m high, floor 2.10 m long, seat 20 cm above the floor. Hang the two-part doors on it. Sit in it, sleep in it, climb out of it, one leg at a time. The method is in the [Phase 1 guide](guides/phase-1.md), test 1, but use these sizes.
4. **Next: the detailed 3D model** with every main part, moving parts, weights and an airflow view. A computed airflow view is good for comparing shapes. It cannot prove that the aircraft is safe.

## 14. How far to trust these numbers

- **Land runs** of two Cessnas come out within about 15 % of their handbooks.
- **Drag** is set from the published cruise speeds of real bush planes. One figure, the Husky on 31-inch tyres, is a single owner's report.
- **Weight:** the same formula gives 519 kg for the Bearhawk Patrol, before our 8 % margin. Published values run from 431 to 521 kg. So the formula is careful rather than hopeful.
- **Side by side seating, the swinging arms and the lift of the flaps** have no direct proof yet.
- **Not calculated at all:** ground handling with a tail wheel in gusts, and twisting of crankshaft and propeller blades. Side wind, spins, [engine cooling](cooling.md) and [shaking](vibration.md) have a first estimate only.
- **Web sources** were mostly read as search summaries. Check the original before relying on a figure.

## Words used here

- **Automatic propeller**: changes the angle of its blades by itself, like an automatic gearbox.
- **Empty weight, useful load**: the aircraft alone; and everything you put into it, fuel included.
- **Knot (kt), nautical mile (nm)**: 1.85 km/h and 1.85 km.
- **Spar**: the main beam inside the wing.
- **Stall**: when the wing flies too slowly and stops lifting.
- **Strut**: a slanted bar that holds the wing from below.
- **Tailwheel aircraft**: two main wheels in front and a small one at the tail. Better on rough ground, harder to keep straight.

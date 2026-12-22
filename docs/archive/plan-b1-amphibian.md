# X1: the plan

> **Archived.** This is the plan for B1, an amphibian with a boat hull. On 22 December 2026 the owner chose a land aircraft with a bolt-on float kit. The current plan is [PLAN.md](../PLAN.md). One correction: B1's comparison with a land aircraft used too little drag for the land aircraft, so the real gap in fuel is smaller than stated here.

Version 3, 22 December 2026. New in this version: rugged first, big folding wheels on long springs, side skis, a hull sealed like a boat, and cheaper ways to build. An independent review then found mistakes in version 2, now corrected: the aircraft is heavier, needs longer runs, and does not yet meet all its limits.

X1 is the working name of a private, non-commercial, home-built aircraft: two seats, room behind them to sleep or carry bags, able to use land and water without adding parts. It should be tough before it is pretty.

> **Status: concept.** Nothing here has been built or tested, and no drawing here is fit to build from. Performance figures are *estimates* from the model in [`analysis/`](../../analysis), unless marked otherwise. The plan was drafted with an AI assistant and has not been checked by an aircraft engineer. That check is part of the plan.

## 1. The short answer

**We have not found a reason why the idea cannot work, but today's design is too heavy.** On paper, one light two-seater can use runways, grass, dirt tracks, gravel, sand, calm water and some snow and ice without adding parts. Rough water, steep or blocked ground and unknown snow stay out of reach. No aircraft can use "any terrain", so this plan gives each surface its own limit.

**The design to start from** has a boat-shaped belly, a small float on each side, and big soft wheels on long springs that fold up into those floats. The wings are simple, braced with struts and covered with fabric. The engine sits above the wing with its propeller at the back, high above stones and grass. Fully loaded it weighs 980 kg. Our best estimate, in calm air at sea level:

- a take-off run of about 190 m on grass or a dirt track, 265 m on water and 310 m on soft sand
- about 14 litres of fuel per 100 km at 90 knots (167 km/h)
- about 270 nautical miles (500 km) of range with two people and 40 kg of bags.

**It does not yet meet all its limits.** All ten limits in section 2 are met together in only about 5 cases out of 100. It must lose about 50 kg, or you must give something up. That is the main job of the next version.

**Being rugged has a price.** Compared with small wheels, the big ones make the aircraft 99 kg heavier and add 1.8 litres per 100 km. In return they cut the run on soft sand by 40 %. On a firm strip they change almost nothing.

**Using water has a bigger price.** The same aircraft without water would weigh about 280 kg less and burn 34 % less fuel. Ask yourself how often you will really use water.

**Nobody sells this combination.** We found no aircraft, to buy or to build, that uses all these surfaces without added parts and carries this load ([precedents](../research/market-and-precedents.md)).

**The main risk is not physics. It is time.** An original amphibian means roughly 5,000 to 7,000 hours of work: 10 to 14 years at 10 hours a week. By one second-hand estimate, only about 1 in 10 aircraft started from plans ever fly.

**There is an easier route.** Build a proven bush plane from a kit or plans and put it on bought amphibious floats. With the same engine it would burn about the same fuel, though the usual kits with their usual engines burn more. Others have already proved that it flies. Its weak points are rough ground, because such floats roll on small wheels, and snow. With a first-time builder's priorities, this route clearly wins.

**Recommendation.** Develop the original design through Phase 1 only: about a year and USD 2,000 to 8,000 for a cabin mock-up, test pieces, and a quarter-scale model that floats and flies. Then choose with evidence: your own design, a proven aircraft on floats, or stop. If flying within three or four years matters more to you than designing, take the proven route now.

**Do these three things first:** fly in an amphibian with an instructor, join your country's homebuilders' association, and build the cabin mock-up and lie down in it.

## 2. The aircraft as it stands today

This version is called B1. Its job is to be criticised and improved.

![Three-view sketch of baseline B1](../figures/baseline-three-view.svg)

| What | Best estimate | Likely range (8 times in 10) | Must | Goal | Chance to meet must / goal |
|---|---|---|---|---|---|
| Slowest flying speed, landing flap | 39 kt | 38.7 to 40.1 | 45 | 38 | 100 % / 0 % |
| Take-off run, short grass | 188 m | 174 to 202 | 200 | 150 | 87 % / 0 % |
| Take-off run, rough dirt track | 192 m | 178 to 207 | 200 | 150 | 75 % / 0 % |
| Take-off run, soft sand | 308 m | 267 to 376 | 300 | 250 | 41 % / 2 % |
| Take-off over a 15 m obstacle, grass | 340 m | 317 to 365 | 330 | 280 | 30 % / 0 % |
| Take-off run, calm water | 267 m | 235 to 308 | 300 | 250 | 85 % / 28 % |
| Climb at sea level | 3.1 m/s | 2.9 to 3.5 | 3 | 4 | 71 % / 0 % |
| Fuel at 90 kt | 14.1 L/100 km | 13.1 to 15.4 | 15 | 13 | 80 % / 9 % |
| Useful load (people, bags, fuel) | 289 kg | 253 to 316 | 280 | 310 | 62 % / 18 % |
| Range with 220 kg of people and bags | 266 nm | 81 to 377 | 300 | 400 | 41 % / 3 % |

*Must* is the limit below which the aircraft no longer does its job. *Goal* is what we aim for. All conditions are full weight, sea level, no wind. These middle values include our known optimism, so they are a little worse than the plain model results in section 3. The chances only cover the uncertainties we thought of, and only hold if our formulas are right.

**What the table says: weight decides everything.** B1 meets all the "must" values together in about 5 cases out of 100. That is far from good enough to build. The obstacle take-off, range and soft sand fail most often. Each extra kilogram of structure costs 5 nm of range. Each extra kilogram of people or bags, if you keep the same performance, makes the whole aircraft 2.8 kg heavier.

**Losing weight is the way out.** Taking 50 kg out of the empty aircraft and fitting a 1.90 m propeller raises those 5 cases to about 33. Small vortex fins on the wing bring it to about 50, as the study of [four short-field aircraft](../research/short-takeoff-aircraft.md) shows. That is better, but still not enough. The rest has to come from wishes: smaller wheels, less range, fewer bags or a longer soft-sand limit. Smaller wheels alone save about 100 kg once the whole aircraft shrinks with them. **Which wish to give up is your decision,** and it is best made after the tests of Phase 1.

**A real aircraft of almost this size exists.** The Taylor Coot, a two-seat amphibian built from plans, has a 16.7 m² wing, 180 hp and 884 kg at take-off. About 70 had been finished by 2007. Its published empty weight runs from 499 to 658 kg depending on the source; B1 assumes 677 kg, because it carries big wheels, foam and a parachute. The size is believable, and the weight is the number to watch.

| Size | | Weight when empty | |
|---|---|---|---|
| Span, length | 12.0 m, 8.7 m | Engine, installed | 130 kg |
| Wing area | 18.0 m² | Wing and struts | 117 kg |
| Width without wings and tailplane | 2.52 m | Hull and cabin shell | 105 kg |
| Main tyres | 66 cm across, 25 cm wide | Wheels, arms, springs, folding | 92 kg |
| Belly above the ground | 36 cm | Seats, doors, windows, floor | 45 kg |
| Propeller tip above the ground | 1.37 m | Parachute, tail, controls, electrics, propeller | 120 kg |
| Depth in the water | 0.41 m | Side floats, paint, fuel system, foam, seals, shoe | 67 kg |
| Engine, propeller | Rotax 916 iS, 160 hp; 1.78 m, three blades | **Total, with an 8 % margin** | **677 kg** |

The structure is planned for 990 kg, which is also the limit of the largest suitable parachute we found. There is almost no room left for growth. A cheaper, heavier engine fits only after the aircraft has lost weight (section 11).

**Speed costs fuel.** The model gives 13.0 L/100 km at 80 kt, 13.7 at 90, 15.5 at 100 and 19.3 at 110.

**Two people can sleep in it.** With the seats slid forward and folded, the floor is 1.95 m long, 1.14 m wide at the shoulders and 0.85 m at the feet, with 1.12 m of headroom. Used for cargo, the same space holds about 1,100 litres.

![Sleeping space behind the seats](../figures/sleeping-space.svg)

## 3. Where it could land and take off

| Surface | Uses | Take-off run, full load | Limits to respect | Main open question |
|---|---|---|---|---|
| Paved runway | wheels | 170 m | crosswind limit, to be tested | none |
| Short grass | wheels | 185 m | slope, wet grass, hidden holes | none |
| Rough dirt track | wheels | 185 m | ruts, trees and wires beside it, walk or fly over it first | bumps on the nosewheel |
| Gravel | wheels | 185 m | loose stones, taxi slowly | stone damage |
| Long grass | wheels | 200 m | nothing hidden in the grass | belly damage |
| Firm sand | wheels | 190 m | walk it first, tide | salt and sand in the wheel wells |
| Soft wet ground | wheels | 250 m | keep rolling, do not stop in it | nosewheel digging in |
| Soft sand | wheels | 280 m | lighter load, keep rolling | friction differs from beach to beach |
| Calm water | hull | 230 m | waves up to about 30 cm (assumption) | spray, bouncing, salt |
| Dry snow | hull and side supports | 200 m | flat, known depth, nothing buried | friction, getting moving again |
| Wet snow | hull and side supports | 260 m | as above, may stick when parked | friction could be much higher |
| Ice | wheels | as paved | thickness measured first | stopping: 340 m, or 155 m if the propeller can reverse |

Landing from 15 m height needs about 420 m on grass and 410 m on water, including the approach. The rolling part is about 160 m on each. **So landing, not take-off, decides how short a grass strip may be.**

**Heat and height matter.** At a lake 1,500 m up on a hot day, the water run grows from 230 to 325 m, and the grass run from 185 to 245 m.

## 4. Built for rough ground, snow and water

**The wheels are the biggest change from the first version.**

- **Big soft tyres.** At 0.7 bar they press on the ground half as hard as normal small tyres, so they sink less and roll over smaller holes.
- **One long arm for each wheel,** like the rear suspension of many off-road cars, with a spring and a damper. It gives about 22 cm of wheel travel. The model says that is enough to touch down at 3.2 m/s, nearly 30 % harder than a normal firm landing (2.5 m/s), with no more than three times the normal load on the wheels.
- **The same arm keeps turning and folds the wheel up** into an arch in the side float. One mechanism does two jobs.
- **The wheels run outside the propeller's path.** Stones thrown straight back pass beside it, and its tip stays 1.37 m above the ground. On most bush planes the propeller is the first thing to hit grass and stones.
- **The belly is 36 cm above the ground** and has a sliding shoe that can be replaced.

![Take-off runs with three wheel sizes](../figures/wheels.svg)

**What stays delicate:** the nosewheel. The engine sits high, so full power presses it down to two and a half times its normal load. On soft ground, hold the stick fully back and add power slowly.

**Snow needs one more thing than the first version had.** Your idea of side skis uncovered a real gap. On hard snow the belly alone is like a knife edge: the aircraft would lean 17 degrees and rest on a wing tip.

![The belly needs side supports on hard snow](../figures/snow-support.svg)

There are two ways to fix it:

1. **Simple, for the first aircraft:** hold the wheels at the height of the keel, so the tyres steady it on ice and hard snow. In soft snow the hull sinks in and the side floats steady it. Weight: only the sliding shoe. This is a third wheel position, and as dangerous on water as wheels down, so the warning must cover it.
2. **Better on snow, for later:** side floats that lower and become skis, with suspension. Section 7 has the price.

Snow and ice remain the least proven part. We found no light hull approved for landing on snow with nothing added, and no measured friction for one. The shoe has to be tested on its own, on a sled, before the hull design is final.

**Keeping water out works like on a good boat,** in three layers:

1. **One sealed skin.** Glass cloth and epoxy resin cover the hull inside and outside, and every seam is overlapped with cloth. No bolt goes through the bottom: the shoe is screwed into solid blocks glued to the inside.
2. **Nothing sticks through it.** Wheels, arms and springs sit outside the hull, in the side floats. The nosewheel has a box of its own, closed off from the hull. Doors and hatches have rubber seals, and the lowest door sill is 39 cm above calm water.
3. **Separate compartments for the day a rock makes a hole.** No resin can prevent that. The cabin floor is watertight, with three closed bays below it. The bow and the tail are closed by full-height walls. With any two neighbouring spaces open to the lake, the cabin included, the aircraft still floats upright and the sill stays 19 cm above calm water. If the floor leaked too, only 10 cm would be left. The older United States rule for seaplanes of this size asked for one flooded space.

**A little water always gets in,** from seepage and condensation. So every compartment has a drain plug, a water sensor and a small vent high up, and is checked before each flight. This matters in the air too: with a light pilot alone, 60 litres of unnoticed water in the tail would remove all stability. Foam blocks fill most of that space, and come out for inspection.

## 5. Why this layout

We sized nine layouts for the same job: two people, 220 kg of people and bags, 400 nm, the same field lengths.

![Nine layouts compared](../figures/layout-comparison.svg)

- **The tundra-tyre aircraft on the dossier's cover (A)** is the lightest and cheapest, but it cannot touch water.
- **The boat hull with a rear propeller (C)** is a proven way to add water and keeps the propeller away from the ground. It is the baseline.
- **The same hull with the engine in front, on a pylon (D)** is nearly equal. It is the backup if a rear engine cannot be cooled.
- **A bush plane on amphibious floats (B)** is about 45 kg heavier and burns slightly less, and every part of it already exists. Its floats roll on small wheels. Owners on pilot forums mostly keep such floats to pavement, good grass and smooth gravel ([example](https://www.supercub.org/forum/threads/aluminum-or-composite-amphibs-for-pa18-on-rough-gravel-strip.64176/)).
- **Hydrofoils, air cushions, a tail propeller, two engines, or a full hybrid (E to I)** are unproven, heavier or both.

**Which one wins depends on whose priorities count.** We varied the weights and scores thousands of times to see how firm the ranking is.

| Priorities | Hull, rear propeller (C) | Bush plane on floats (B) | Hull, front propeller (D) |
|---|---|---|---|
| Yours today: rugged, safe, affordable | **first in 45 % of cases** | 35 % | 17 % |
| A first-time builder's: safety, simplicity and low risk | 24 % | **first in 69 % of cases** | 6 % |
| The first dossier's: efficiency and cost | 30 % | **first in 58 % of cases** | 10 % |

So the hull is the right choice only if rough ground really matters to you, and even then it is not a landslide. That is the decision to make at Gate 1.

## 6. What each wish costs

Every extra wish makes the whole aircraft grow, because more weight needs more wing, more power and more fuel. This chart shows the full price, after the aircraft has been resized to still do its job.

![What each wish costs](../figures/wish-price.svg)

- **Two seats instead of four** is the best decision so far. Four seats would add 752 kg.
- **A grass run of 100 m instead of 150 m** costs 305 kg and almost half as much fuel again. Flying light and into wind is free: 100 kg less on board shortens the run to about 145 m, and a 10-knot headwind to about 120 m.
- **Simple strut-braced wings** save 92 kg against clean metal ones, are easier to build and repair, and burn slightly less. They are now part of the design.
- **Landing slower than 38 kt** adds weight quickly. Landing faster saves nothing.

## 7. Your ideas

Each one was tested on the same aircraft. The full reasoning is in [founder-ideas.md](../founder-ideas.md).

| Idea | Verdict | Why |
|---|---|---|
| Rugged before fancy | **Yes, now rule number one** | It changed the wheels, the wings and the ranking of the layouts. |
| Big tundra wheels that fold away | **Yes, 26 inch** | They make soft ground usable. 31-inch ones add another 53 kg. |
| Suspension like a 4x4 | **Yes** | Long arms with spring and damper. Bush planes already use shock absorbers from off-road racing. |
| Side skis that are also the floats | **Yes, designed in now, added second** | They fix the snow problem. Price: 90 kg and 9 % more fuel, against 162 kg and 18 % for separate skis. |
| Belly that floats | **Yes** | It is the core of the design. |
| Hull sealed so that no water gets in | **Yes** | Resin and glass inside and outside, no hole below the waterline. Compartments stay as the backup. See section 4. |
| Cheaper build | **Yes: from about 229,000 to 148,000 dollars** | The engine and bought parts decide the cost, not the hull material. See section 11. |
| Very efficient, military-style propeller | **Buy a good one** | Large and slow is what helps. Going from three blades to eight gains 1 to 2 % here. |
| Tricks from the CH 701, Carbon Cub and DRACO | **Yes to three of them** | Low weight, a bigger propeller and small vortex fins work together. Fixed slats and huge power cost too much range or fuel. [Study](../research/short-takeoff-aircraft.md). |
| Best possible engine | **Rotax 916 iS, or a used Lycoming O-360** | The first is lighter and better at height. The second saves about 39,000 dollars, but fits only if the aircraft first loses weight. |
| Side floats that fold away in flight | **No** | It adds 50 kg and saves no fuel. |
| Jets, rockets or nitrous | **No** | They help take-off, but bring fire, legal and engine-damage risks. |
| Two electric boosters | **No longer recommended** | Parts on sale today weigh about 100 kg, not the 40 kg we first assumed. Leaving 100 kg at home works better. |
| Lithium batteries | **Not for flying** | A 300 nm trip would need 1,900 kg of batteries, against 69 kg of petrol. Even emergency power needs 57 to 84 kg. |
| Full hybrid | **No** | 287 kg heavier and 24 % more fuel. |
| Two seats, space to sleep, light | **Yes** | It is the first requirement. |

**On being original.** Be original in one place and copy everywhere else. The place that deserves it here is the landing gear: one leg that handles rough ground, water and snow. The wing, the hull shape, the engine and the building method should all be things that others have already flown.

## 8. Design rules for the next version

1. **Rugged before sleek.** If a choice is between looks or speed and toughness, toughness wins.
2. **Weigh every part and write it down.** Nothing goes on board without an entry in the mass list.
3. **Repairable in a field.** Wheels, brakes, belts, struts, fabric and the shoe can be fixed with hand tools.
4. **The hull is sealed like a boat, and floats even when holed.** No opening below the waterline except drain plugs. A watertight floor over closed bays, full walls at bow and tail, foam in the tail (section 4).
5. **The side floats keep it upright at rest.** Without them it rolls over. Nobody stands on them: a person's weight on one float can roll the aircraft over, and the propeller is close.
6. **The tail sits in the propeller's wind.** The engine is high, so full power pushes the nose down and losing power lets it rise. This is the first handling question for the scale model.
7. **The wing stalls gently and gives warning.** On Burt Rutan's SkiGull, the closest precedent, the wing stalled without warning on its first flight.
8. **One simple wing.** Same width from root to tip, identical ribs. Outer wings and tailplane come off so that it fits a trailer.
9. **The keel shoe is a wearing part.** It bolts on and can be replaced in an hour. Hull strength never depends on it.
10. **The cabin has no wall across it.** The main frame is an open ring, so two people can lie flat.
11. **Fuel sits in a sealed, vented bay under the floor,** with a vapour alarm. No refuelling with people inside.
12. **The engine never runs while someone sleeps, and there is no stove, heater or flame in the cabin.** The fuel is under the floor. A carbon monoxide alarm is always on.
13. **Two ways out, on opposite sides,** that open from inside and outside, under water and upside down.
14. **Solo flight needs about 15 kg in the bow,** strapped down and clear of the pedals.
15. **Small electronics, nothing automatic in charge.** One device records data and warns: "wheels down, water below". It can never move a control.
16. **Buy what others have proven:** engine, propeller, parachute, wheels, brakes, seat belts, instruments.
17. **Build only with methods that amateurs have finished at this size.** The first candidate is an Osprey-style hull: a wood frame covered with foam and fibreglass, without moulds.

## 9. Safety: what can go wrong and what the design does about it

The full list is in the [risk register](../registers/risks.md). Accident figures and sources are in the [precedents study](../research/market-and-precedents.md).

| Danger | What is known | What X1 does |
|---|---|---|
| Landing on water with the wheels down | 35 accidents in the United States in 2008-2022. Only amphibians can make this mistake. | A warning that knows water from land, wheels the pilot can see, a spoken check. Goal: stay upright even if it happens. Big wheels make this harder, so it is tested early on the model. |
| Losing control | The deadliest cause for seaplanes: 33 of 77 fatal accidents, slow turns and bad landings included. | Gentle stall, angle-of-attack display, generous tail, strict training. |
| Trapped after turning over | In Canada, 54 % of seaplane deaths in 1995-2019 were people who drowned inside the cabin. | Two exits, life jackets worn, underwater escape training for both people. |
| Too heavy or out of balance | Two finished amphibians came out 14 % over their planned weight. | An 8 % margin, a weekly mass log, weighing at each gate. |
| Engine stops after take-off | Engine failure is among the top causes in homebuilts. | Proven engine without modifications, parachute, practice, short trips over land first. |
| First flight of a new design | About 1 new homebuilt in 130 has an accident on its first flight. | An experienced amphibian test pilot flies first, alone, after a review by an engineer. |

**Rule that overrides the others:** no person flies in anything whose strength, balance and stability have not been checked by a qualified aircraft engineer.

## 10. The rules

This is research and not legal advice. Details and sources are in the [regulatory study](../research/regulatory-paths.md).

- **Register X1 as an amateur-built aircraft in your home country.** The United States, France, Germany, the United Kingdom and Canada all accept an original design by a private person.
- **Until the country is known, design to the strictest limits found:** two seats, a piston engine of at most 150 kW, daytime flying in good weather, and a strength file based on the European light-aircraft code CS-23.
- **Keep rockets and jets off the aircraft.** We found no approval path for take-off rockets in any of these countries.
- **Landing is a separate permission.** An aircraft that can land on a lake or a track is not automatically allowed to. In France, for example, the prefect authorises inland waters.
- **You need a pilot licence and training on water.** Start early: it is also the best way to learn what the design needs.

## 11. Time and money

**A comfortable build costs about USD 229,000. A thrifty one costs about USD 148,000.** Both include 20 % for surprises. These are our estimates, and no supplier has quoted yet. When the prices are varied at random, the middle result is 244,000, so plan for that. Licence, training, trailer, taxes and freight are not included. If every item came in dear, the total would be about 371,000.

![Cost of each part of the build](../figures/build-cost.svg)

**The engine and the bought parts decide the cost.** All the raw materials for hull, wings and paint are only about a seventh of the total. A cheaper hull material would save a few thousand dollars at most. The savings that count, with the full list in [cheaper-build.md](../cheaper-build.md):

| Choice | Saves, USD | What it costs you |
|---|---|---|
| Used Lycoming O-360 and used automatic propeller | about 39,000 | 58 kg more at take-off, 16 % more fuel, 455 m instead of 310 m on a hot mountain lake. For 300 nm it would weigh 1,027 kg, above the 990 kg limit, so the aircraft must first lose about 40 kg. |
| Simple daytime instruments, partly used | about 7,000 | no glass cockpit |
| Club workshop, borrowed tools | about 6,000 | travel, shared time |
| Used wheels and brakes, second-hand fittings | about 6,000 | time to find and check them |

**Do not save on** the engineer's review, the parachute for the first flights, the tyres or the escape training.

**Flying it costs about USD 121 per hour** at 100 hours a year, if you maintain it yourself, use road petrol, keep it on a trailer and insure only the damage you may cause to others. At 50 hours a year it is about 163. The thrifty version costs about 126 per hour, or 145 if its older engine has to use aviation fuel.

![Cost per flight hour](../figures/cost-per-hour.svg)

**Building time.** Our estimate for the original design is 5,000 to 7,000 hours. Reported times for a plans-built aircraft are 3,000 to 5,000 hours, and for a kit 500 to 2,000.

| Hours you can give each week | Own design | Plans | Kit |
|---|---|---|---|
| 10 | 10 to 14 years | 6 to 10 years | 1 to 4 years |
| 20 | 5 to 7 years | 3 to 5 years | 6 months to 2 years |

**Building is not the cheap way to fly an amphibian.** Used Lake amphibians are advertised for [about USD 60,000](https://www.controller.com/listing/for-sale/259383009/1970-lake-la-4-slash-200-piston-amphibious-slash-floatplanes) to [140,000](https://globalplanesearch.com/aircraft/6765614-1973-lake-la-4-200-for-sale-in-calgary-ab), and a share in one costs less. You build X1 because you want to build it.

## 12. The phases, and when to stop

Each phase answers the biggest open question for the least money. At each gate there are three honest answers: go on, change, or stop. Stopping at a gate is a result and not a failure.

### Phase 0: Decide (3 months, under USD 1,500)

Fly in an amphibian. Join the homebuilders' association. Answer the questions in section 17. Pick the country. Find an aircraft engineer willing to look at the concept.

**Gate 0:** the mission fits on one page, you can name the country and its rules, and you have at least 8 free hours a week.

### Phase 1: Prove the shape small (9 to 12 months, USD 2,000 to 8,000)

The step-by-step instructions are in the [Phase 1 guide](../guides/phase-1.md).

- **Cabin mock-up** in wood and cardboard, full size. Two people enter, sleep, and get out in the dark.
- **Quarter-scale model** of 15.3 kg and 3.0 m span. It floats, is towed, then flies from land and water by radio control. A model this size may need permission, so ask a model-flying club first. At this scale the stall should be near 20 kt.
- **Test pieces**: three small panels of the hull material, loaded until they break; one sealed box left under water for a month and weighed; one keel-shoe sample pulled over grass, sand and snow; one big tyre pulled over the same sand as a small one.
- **Version B2 of the design**: updated weights, the full 3D model, an engineer's first reading.

**Gate 1, the big decision.** Go on with your own design only if all of these are true:

- the model gets off the water without bouncing, and behaves when power is cut (how gently the real wing stalls cannot be judged at this size)
- it floats level at every loading, and with a compartment flooded
- repeated wheels-down water landings of the model have shown how often it flips, and a way to prevent it
- the design meets its limits on paper in at least 80 cases out of 100, at no more than 980 kg, with its 8 % margin unused
- the engineer found nothing that stops the project
- you worked at least 8 hours a week in the last three months, and enjoyed it.

If not, choose the bush plane on floats, buy a used amphibian, or stop.

### Phase 2: Design it properly (12 to 24 months, USD 10,000 to 25,000)

Loads, structure, a full computer model of every part, systems, and a safety analysis. Two written quotes for each expensive item. A sled test of the shoe and side supports at true weight and speed. First contact with the authority.

**Gate 2:** the engineer signs a written review, the parts list weighs no more than planned, the authority has answered in writing, and the money for Phase 3 is there.

### Phase 3: Build the risky parts first (12 months, USD 20,000 to 45,000)

A full-size section of the hull. A piece of the main wing beam, loaded to 1.5 times the highest expected load. One complete wheel arm, dropped, driven over blocks, then folded 200 times in salt spray. The engine and propeller, bought at the start of this phase after Gate 2, run on a stand on a hot day.

**Gate 3:** every part passed, the aircraft as weighed so far still fits the plan with half of its margin left, and the money for the rest is secured.

### Phase 4: Build the aircraft (3 to 8 years, about USD 90,000 to 150,000)

Hull, wing, tail, systems, engine, in that order. Weigh each part. Have each closed structure inspected before it is closed. Finish with a load test of wing and tail, and a leak test of every compartment. Do the flooding test on the bare hull, before engine and instruments go in.

**Gate 4:** inspections signed, weight and balance measured, load test passed, test pilot chosen.

### Phase 5: Test it (6 to 12 months, about USD 10,000)

Slow taxi, fast taxi, first flight from a long runway, slow flight and stalls at height, speed raised in small steps, balance moved in small steps. Then grass, dirt, sand, planing runs on calm water, water take-off, small waves, and snow last. Record everything.

**Gate 5:** measured numbers replace every estimate in this plan. Only then does a passenger come aboard, and only then does the word *verified* appear.

## 13. The first 90 days

| Weeks | Do this | Done when |
|---|---|---|
| 1 | Answer the questions in section 17 | The answers are in the [decision log](../registers/decisions.md) |
| 1-2 | Weigh yourself, your usual passenger and your camping bags | Real numbers replace the 220 kg assumption |
| 1-3 | Join the homebuilders' association and visit one workshop | You have spoken to someone who finished an aircraft |
| 2-6 | Take two lessons in an amphibian or floatplane | You have felt a water take-off, a crosswind and docking |
| 3-6 | Build the cabin mock-up ([how](../guides/phase-1.md)) | Two people slept in it for a night |
| 4-6 | Write to three engineers and to the authority | One engineer agrees to a first reading |
| 5-8 | Make the first foam-and-glass panel and break it | You know if you like the work, and what it weighs |
| 6-12 | Build the small float model, then start the quarter-scale one | The small one floats level and planes when towed |
| 10-12 | Visit or video-call an owner of a Coot, Osprey, SeaRey or Lake | You have a list of what they would do differently |
| 13 | Hold Gate 0 | Go on, change or stop, in writing |

Do not buy an engine, a propeller or full-size materials in this period.

## 14. The next round: a full 3D model

Once you agree on the overall design, the next round is a complete 3D model that you can turn, open and move. It will contain:

- **every main part**, with its name, job, material, weight, notes and open questions
- **moving parts you can operate**: wheels and springs, side floats and skis, flaps, rudder, doors, seats that fold into the bed
- **views** from outside, cut open, and pulled apart
- **live weight and balance**, so that moving a bag moves the centre of gravity
- **a wind-tunnel view** with flow lines, pressure colours, lift and drag at different speeds and angles.

**What the wind-tunnel view can and cannot do.** It is good for comparing two shapes and for finding obvious trouble spots. It cannot prove that the aircraft is safe, and it is weakest exactly where it matters most: the stall, the propeller behind the cabin, and water. The scale model has to confirm it.

**A first simple 3D sketch already showed problems the flat drawings hid.** The next version has to solve them:

- the wing and engine sit up to 56 cm above the sloping rear roof, so they need a proper mount, and its weight
- the nosewheel box fills much of the bow, where the ballast for solo flight was meant to go
- the tailplane passes through the rudder as drawn, and the fin is smaller than the 2.0 m² the calculation uses
- the folded tyres dip about 5 cm into the water
- moored empty, the aircraft leans a few degrees until a side float holds it. The side floats should sit a little lower or be a little larger
- the floor is only 45 cm wide at the feet, although the space is wider half a metre up
- the propeller passes 10 cm from the tail boom, which is tight if the boom bends.

**To agree first,** because changing them later means redrawing everything:

| Question | Our proposal |
|---|---|
| Overall layout | Boat hull, rear propeller, strut-braced high wing |
| Main wheels | 26 inch, on long arms, folding into the side floats |
| Snow | First aircraft: wheels held at keel height. Later: side floats that lower as skis. The fittings are there from the start. |
| Wings | Our own 12 m wing. Option: Super Cub size (10.8 m), so that existing kits and drawings can be used |
| Engine | Rotax 916 iS drawn first. The Lycoming O-360 only if the aircraft loses about 40 kg |
| What to give up | Weight, wheel size, range or bags: today's version cannot have them all |
| Cabin | 1.95 m to lie down. Your height decides. |

## 15. What changed from the first dossier

| The dossier said | The plan now says | Why |
|---|---|---|
| Land and water without adding parts, but also swappable gear and four variants | One aircraft, one configuration | The two ideas contradict each other. One set of parts is lighter and safer. |
| Cover image with tundra tyres and a nose propeller | Tundra tyres stay. The propeller moves to the back, above a boat hull. | The aircraft in the image cannot use water. |
| Sleek and premium | Rugged first | Your decision |
| An AI platform at the centre | A data recorder and one warning | Nothing electronic may be needed to fly it. |
| A company, brand and product line | A personal project | Your decision. It removes most of the cost and paperwork. |
| Targets left open | Must and goal values for each | Without numbers no design choice can be judged. |

**The dossier's seven open decisions**

| Decision | Status |
|---|---|
| Main mission | Proposed: two people, 40 kg of bags, 400 nm, sleep aboard |
| First country | **Open: yours to decide** |
| Payload | Proposed: 220 kg. Confirm with real weights. |
| First configuration | Proposed: hull. Final choice at Gate 1. |
| Engine type | Proposed: piston engine on road petrol. Which one: Gate 2. |
| Ownership model | Decided: personal, self-built, not for sale |
| Limit for AI | Proposed: may warn and record, never control |

Of its "first 10 actions", this repository now contains first versions of the mission, payload, weight budget, engine comparison, layout study, risk register and cost model. Still open are the country, the main operating area, and the formal review at Gate 1.

## 16. How far to trust these numbers

**Compared with five real aircraft.** Three of them, the amphibians, also helped to set the water constants, so this is a check only for land runs. The model predicts land take-off runs within about 15 % and water runs within 15 % for the ICON A5 and the Lake. For the SeaRey it is 68 % too long, which we believe comes from an optimistic brochure figure. It over-predicts the climb of the two Cessnas by 15 to 22 %, so the ranges in section 2 use a lower climb.

**An independent reviewer** recalculated the main figures. Thrust, power, climb and fuel agreed within about 5 %. The reviewer expects even less lift than we use now, and so runs a few percent longer.

**Water drag has now been compared with real tank tests** of three flying-boat hulls from the 1930s ([NACA TN 576](https://ntrs.nasa.gov/citations/19930081331)). Our formula was too kind at high speed. With a hull that wet, X1 would need about 315 m of water instead of 230 m. The modern ICON A5 does much better than those old hulls, so the plan now carries the whole range between them. The tow test in Phase 1 decides.

**What it cannot see:** stability and control in detail, bouncing on the water or on bumps, spray, waves, strength, vibration, engine cooling, and how the aircraft feels to fly. That is why models, test pieces and an engineer come before any full-size part.

**The weakest assumptions:** weight of the hull and of the wheel arms, hull drag, how well a rear propeller works behind this cabin, and friction on sand and snow. Each has a planned test. All are listed in the [assumptions register](../registers/assumptions.csv), which the model writes itself.

**Research limit:** web pages could not be opened during this study, only search summaries of them. Check the original before relying on any quoted figure.

## 17. Questions only you can answer

1. **Which country** will the aircraft be registered and flown in?
2. **What do you and your usual passenger weigh,** with clothes, and how tall are you both? Each kilogram counts more than twice.
3. **What can you spend** in total, and per year?
4. **How many hours a week,** and do you have a dry workshop of at least 10 by 6 m?
5. **Do you fly already?** Have you built anything in wood, composite or metal?
6. **Where will you fly most:** dirt tracks, sand, lakes, sea, high mountains, snow each winter? How many landings in ten would be on water?
7. **What matters more:** flying in a few years, or creating your own design?

## 18. Name and sharing

**Name.** For a private aircraft, any name works. Names only need a legal check if something is ever sold. Three things to know about your ideas: *Explorer* and *Ranger* are already used by other aircraft, *Frontier* by a kit, and *V-01* looks like *V-1*, the flying bomb. *Nomad* is also a known Australian aircraft with a poor safety record. Two suggestions that we did not find on an aircraft: **Cairn**, the pile of stones that marks a path, the same word in English and French, and **Portage**, carrying a boat over land between two waters.

**Sharing.** This repository is public. Its AGPL licence was written for software, so drawings and documents may need another one before others use them. Until Gate 5, keep the warning at the top: a stranger could try to build from unfinished drawings. New mechanisms are described here only in general terms, because publishing an invention can end the right to protect it. The details stay with you.

## Words used here

- **Amphibian**: an aircraft that uses land and water.
- **Empty weight, useful load**: the aircraft alone; and everything you put into it, fuel included.
- **Hull**: the boat-shaped belly. The **step** is a notch in it that lets it break free of the water. The **keel** is its lowest line.
- **Knot (kt), nautical mile (nm)**: 1.85 km/h and 1.85 km.
- **Planing**: skimming on top of the water, like a speedboat.
- **Reverse**: turning the propeller blades to push air forward and slow down.
- **Stall**: when the wing flies too slowly and stops lifting. Stall speed is the slowest flying speed.
- **STOL**: short take-off and landing.
- **Strut**: a slanted bar that holds the wing from below.
- **Tractor, pusher**: a propeller in front, pulling; a propeller behind, pushing.
- **Tundra tyre**: a big, soft, low-pressure aircraft tyre for ground without a runway.

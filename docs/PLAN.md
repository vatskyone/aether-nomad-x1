# X1: the plan

Version 1, 22 December 2026.

X1 is the working name of a private, non-commercial, home-built aircraft: two seats, room behind them to sleep or carry bags, able to use land and water without adding parts.

> **Status: concept.** Nothing here has been built or tested, and no drawing here is fit to build from. Performance figures are *estimates* from the model in [`analysis/`](../analysis), unless marked otherwise. The plan was drafted with an AI assistant and has not been checked by an aircraft engineer. That check is part of the plan.

## 1. The short answer

**The idea works on paper, with limits.** One light two-seater can use runways, grass, gravel, firm sand, calm water and some snow and ice without adding parts. Soft sand, rough water and steep or blocked ground stay out of reach. "Any terrain" is not possible for any aircraft, so this plan gives each surface its own limit.

**The design to start from** has a boat-shaped belly, two small fixed side floats, wheels that fold up, a replaceable sliding shoe under the keel, and one engine above the wing with its propeller at the back. Fully loaded it weighs 920 kg. The model expects:

- a take-off run of about 155 m on grass and 195 m on water
- about 12 litres of fuel per 100 km at 90 knots (167 km/h)
- about 400 nautical miles (740 km) of range with two people and 40 kg of bags.

**Nobody sells this combination.** We found no aircraft, to buy or to build, that uses all these surfaces without added parts and carries this load ([precedents](research/market-and-precedents.md)).

**The main risk is not physics. It is time.** An original amphibian means roughly 5,000 to 7,000 hours of work: 10 to 14 years at 10 hours a week. By one second-hand estimate, only about 1 in 10 aircraft started from plans ever fly.

**There is an easier route.** Build a proven bush plane from a kit or plans and put it on bought amphibious floats. It would be heavier, burn about 10 % more fuel and need skis for snow, but others have already proved that it flies. When we score the options with a first-time builder's priorities, this route wins.

**Recommendation.** Develop the original design through Phase 1 only: about a year and USD 2,000 to 8,000 for a cabin mock-up, test pieces, and a quarter-scale model that floats and flies. Then choose with evidence: your own design, a proven aircraft on floats, or stop. If flying within three or four years matters more to you than designing, take the proven route now.

**Do these three things first:** fly in an amphibian with an instructor, join your country's homebuilders' association, and build the cabin mock-up and lie down in it.

## 2. The aircraft as it stands today

This version is called B0, the first baseline. Its job is to be criticised and improved.

![Three-view sketch of baseline B0](figures/baseline-three-view.svg)

| What | Best estimate | Likely range (8 times in 10) | Must | Goal | Chance to meet must / goal |
|---|---|---|---|---|---|
| Slowest flying speed, landing flap | 38 kt | 37.6 to 39.0 | 45 | 38 | 100 % / 31 % |
| Take-off run, short grass | 156 m | 145 to 168 | 200 | 150 | 100 % / 24 % |
| Take-off over a 15 m obstacle, grass | 287 m | 268 to 307 | 330 | 280 | over 99 % / 33 % |
| Take-off run, calm water | 193 m | 174 to 215 | 300 | 250 | 100 % / 100 % |
| Climb at sea level | 3.8 m/s | 3.5 to 4.1 | 3.0 | 4.0 | 100 % / 23 % |
| Fuel at 90 kt | 12.1 L/100 km | 11.3 to 13.1 | 14 | 12 | 99 % / 42 % |
| Useful load (people, bags, fuel) | 305 kg | 272 to 330 | 280 | 310 | 83 % / 43 % |
| Range with 220 kg of people and bags | 406 nm | 220 to 469 | 300 | 400 | 78 % / 52 % |

*Must* is the limit below which the aircraft no longer does its job. *Goal* is what we aim for. All conditions are full weight, sea level, no wind. The chances only cover the uncertainties we thought of, so read them as a comparison and not as a promise.

**What the table says: weight decides everything.** All the "must" values together have about 3 chances in 4. The one that fails is range, because an aircraft that comes out heavy has to leave fuel behind. Each extra kilogram of structure costs 6 nm of range. Each extra kilogram of people or bags, if you keep the same performance, makes the whole aircraft 2.8 kg heavier.

**A real aircraft of almost this size exists.** The Taylor Coot, a two-seat amphibian built from plans, has the same 16.7 m² wing, 180 hp and 884 kg at take-off. About 70 had been finished by 2007. Its published empty weight runs from 499 to 658 kg depending on the source; B0 assumes 602 kg. So the size is believable, and the weight is the number to watch.

| Size | | Weight when empty | |
|---|---|---|---|
| Span, length | 12.0 m, 8.5 m | Wing | 132 kg |
| Wing area | 16.7 m² | Engine, installed | 130 kg |
| Width with the outer wings removed | 2.48 m | Hull and cabin shell | 98 kg |
| Depth in the water | 0.39 m | Wheels and retraction | 58 kg |
| Propeller above still water | 0.52 m | Seats, doors, windows, floor | 39 kg |
| Fuel | 120 L | Parachute, tail, controls, electrics, propeller | 106 kg |
| Engine | Rotax 916 iS, 160 hp | Side floats, paint, fuel system | 40 kg |
| Propeller | 1.78 m, three blades | **Total, with an 8 % margin** | **602 kg** |

**Speed costs fuel.** The model gives 11.5 L/100 km at 80 kt, 11.9 at 90, 12.9 at 100 and 15.0 at 110.

**Two people can sleep in it.** With the seats slid forward and folded, the floor is 1.95 m long, 1.14 m wide at the shoulders and 0.85 m at the feet, with 1.12 m of headroom. Used for cargo, the same space holds about 1,100 litres.

![Sleeping space behind the seats](figures/sleeping-space.svg)

## 3. Where it could land and take off

| Surface | Uses | Take-off run, full load | Limits to respect | Main open question |
|---|---|---|---|---|
| Paved runway | wheels | 145 m | crosswind limit, to be tested | none |
| Short grass | wheels | 155 m | slope, wet grass, hidden holes | none |
| Long grass | wheels | 180 m | nothing hidden in the grass | propeller and belly damage |
| Gravel | wheels | 155 m | loose stones, taxi slowly | stone damage to propeller and hull |
| Firm sand | wheels | 170 m | walk it first, tide | salt and sand in the wheel wells |
| Soft sand | not planned | 320 m | wheels dig in | leave it out, or fly very light |
| Calm water | hull | 185 m | waves up to about 30 cm (assumption) | spray, bouncing, salt |
| Dry snow | hull on its shoe | 170 m | flat, known depth, nothing buried | friction, getting moving again |
| Wet snow | hull on its shoe | 210 m | as above, may stick when parked | friction could be much higher |
| Ice | wheels or shoe | as paved | thickness measured first | stopping: 310 m, or 125 m with reverse |

Landing from 15 m height needs about 330 m on grass and 380 m on water, including the approach. The rolling part is about 95 m and 150 m.

**Heat and height matter.** At a lake 1,500 m up on a hot day, the water run grows from 185 to 260 m, and the grass run from 155 to 205 m.

**Snow and ice are the least proven part.** Aircraft that used snow regularly had something made for it under the keel: skis, a skid or an air cushion. We found no light hull approved for landing on snow with nothing added. The shoe has to be tested on its own, on a sled, before the hull design is final.

## 4. Why this layout

We sized nine layouts for the same job: two people, 220 kg of people and bags, 400 nm, the same field lengths.

![Nine layouts compared](figures/layout-comparison.svg)

- **The tundra-tyre aircraft on the dossier's cover (A)** is the lightest and cheapest, but it cannot touch water.
- **The boat hull with a rear propeller (C)** is the lightest proven way to add water. It is the baseline.
- **The same hull with the engine in front, on a pylon (D)** is nearly equal. It is the backup if a rear engine cannot be cooled.
- **A bush plane on amphibious floats (B)** is about 120 kg heavier and burns 10 % more, but every part of it already exists.
- **Hydrofoils, air cushions, a tail propeller, two engines, or a full hybrid (E to I)** are heavier, unproven or both.

**Which one wins depends on whose priorities count.** We varied the weights and scores thousands of times to see how firm the ranking is.

| Priorities | Hull, rear propeller (C) | Bush plane on floats (B) | Hull, front propeller (D) |
|---|---|---|---|
| The dossier's: efficiency, cost and safety first | **first in 51 % of cases** | 28 % | 19 % |
| A first-time builder's: safety, simplicity and low risk first | 17 % | **first in 79 % of cases** | 3 % |

Both answers are fair, and that is the decision to make at Gate 1.

## 5. What each wish costs

Every extra wish makes the whole aircraft grow, because more weight needs more wing, more power and more fuel. This chart shows the full price, after the aircraft has been resized to still do its job.

![What each wish costs](figures/wish-price.svg)

- **Two seats instead of four** is the best decision so far. Four seats would add 729 kg.
- **A grass run of 100 m instead of 150 m** costs 304 kg and half as much fuel again. Flying light and into wind is free: 100 kg less on board shortens the run to about 120 m, and a 10-knot headwind to 100 m.
- **Landing slower than 38 kt** adds weight quickly. Landing faster saves nothing.
- **Wings with struts and fabric** could save about 48 kg at the same fuel use, and they are easier to build. This is the first improvement to try in the next version.

## 6. Your ideas

Each one was tested on the same aircraft. The full reasoning is in [founder-ideas.md](founder-ideas.md).

| Idea | Verdict | Why |
|---|---|---|
| Very efficient, military-style propeller | **Buy a good one** | Large and slow is what helps. Many curved blades pay off at much higher speed and power: going from three blades to eight gains 1 to 2 % here. |
| Best possible engine | **Yes: Rotax 916 iS** | Strong for its weight, burns road petrol, keeps its power at height. UL Power 520i is the reserve. |
| Retractable wide skis | **Not in the first aircraft** | They cost 134 kg and 18 % more fuel. The belly is already a wider ski. A sliding shoe does the job for 24 kg. |
| A belly that floats | **Yes** | It is the core of the design. |
| Retractable side floats | **Keep them fixed** | Retraction adds 52 kg and saves no fuel. They also keep the aircraft upright at rest. |
| Jets, rockets or nitrous | **No** | They help take-off, but bring fire, legal and engine-damage risks. |
| Two electric boosters instead | **Leave room, add later** | They shorten take-off as much as two small jets, and can hold height for a few minutes if the engine stops. |
| Lithium batteries | **As a helper only** | A 300 nm trip would need 1,600 kg of batteries, against 60 kg of petrol. |
| Full hybrid | **No** | 377 kg heavier and 51 % more fuel. |
| Two seats, space to sleep, light | **Yes** | It is now the first requirement. |

## 7. Design rules for the next version

1. **Weigh every part and write it down.** Nothing goes on board without an entry in the mass list.
2. **The hull floats even when holed.** Four watertight walls and foam in the rear hull. In the model, any two neighbouring compartments can flood, cabin included, and the door sill stays about 16 cm above still water.
3. **The side floats are fixed.** Without them the aircraft rolls over at rest.
4. **The tail sits in the propeller's wind.** The engine is high, so full power pushes the nose down and losing power lets it rise. This is the first handling question for the scale model.
5. **The wing stalls gently and gives warning.** On Burt Rutan's SkiGull, the closest precedent, the wing stalled without warning on its first flight.
6. **One simple wing.** Same width from root to tip, identical ribs, outer panels that come off so that it fits a trailer.
7. **The keel shoe is a wearing part.** It bolts on and can be replaced in an hour. Hull strength never depends on it.
8. **The cabin has no wall across it.** The main frame is an open ring, so two people can lie flat.
9. **Fuel sits in a sealed, vented bay under the floor,** with a vapour alarm. No refuelling with people inside.
10. **The engine never runs while someone sleeps.** A carbon monoxide alarm is always on.
11. **Two ways out, on opposite sides,** that open from inside and outside, under water and upside down.
12. **Solo flight needs about 15 kg in the bow.** Later, a battery can be that weight.
13. **Small electronics, no autopilot in charge.** One device records data and warns: "wheels down, water below". It can never move a control. The dossier's AI features wait until the aircraft has flown for a year.
14. **Buy what others have proven:** engine, propeller, parachute, wheels, brakes, seat belts, instruments.
15. **Build only with methods that amateurs have finished at this size.** The first candidate is an Osprey-style hull: a wood frame covered with foam and fibreglass, without moulds.

## 8. Safety: what can go wrong and what the design does about it

The full list is in the [risk register](registers/risks.md). Accident figures and sources are in the [precedents study](research/market-and-precedents.md).

| Danger | What is known | What X1 does |
|---|---|---|
| Landing on water with the wheels down | 35 accidents in the United States in 2008-2022. Only amphibians can make this mistake. | A warning that knows water from land, wheels the pilot can see, a spoken check. Goal: stay upright even if it happens. |
| Losing control when slow and low | The deadliest cause for seaplanes: 33 of 77 fatal accidents. | Gentle stall, angle-of-attack display, generous tail, strict training. |
| Trapped after turning over | In Canada, 54 % of seaplane deaths in 1995-2019 were people who drowned inside the cabin. | Two exits, life jackets worn, underwater escape training for both people. |
| Too heavy or out of balance | Two finished amphibians came out 14 % over their planned weight. | An 8 % margin, a weekly mass log, weighing at each gate. |
| Engine stops after take-off | Engine failure is among the top causes in homebuilts. | Proven engine without modifications, two power supplies, parachute, practice, short trips over land first. |
| First flight of a new design | About 1 new homebuilt in 130 has an accident on its first flight. | An experienced amphibian test pilot flies first, alone, after a review by an engineer. |

**Rule that overrides the others:** no person flies in anything whose strength, balance and stability have not been checked by a qualified aircraft engineer.

## 9. The rules

This is research and not legal advice. Details and sources are in the [regulatory study](research/regulatory-paths.md).

- **Register X1 as an amateur-built aircraft in your home country.** The United States, France, Germany, the United Kingdom and Canada all accept an original design by a private person.
- **Until the country is known, design to the strictest limits found:** two seats, a piston engine of at most 150 kW, daytime flying in good weather, and a strength file based on the European light-aircraft code CS-23.
- **Keep rockets and jets off the aircraft.** We found no approval path for take-off rockets in any of these countries.
- **Landing is a separate permission.** An aircraft that can land on a lake is not automatically allowed to. In France, for example, the prefect authorises inland waters.
- **You need a pilot licence and training on water.** Start early: it is also the best way to learn what the design needs.

## 10. Time and money

**Building it: likely about USD 227,000.** That includes 20 % for surprises. If every item came in cheap it would be about 129,000, and if every item came in dear about 367,000. These are our estimates. No supplier has quoted yet.

| Largest items | Likely cost, USD |
|---|---|
| Engine with exhaust, cooling and wiring | 65,000 |
| Independent engineering review and load tests | 15,000 |
| Hull, side floats and tail | 14,000 |
| Parachute | 13,000 |
| Propeller | 12,000 |
| Wings and flaps | 12,000 |
| Instruments and radio | 12,000 |
| Tools, moulds and test pieces | 12,000 |
| Everything else | 34,000 |
| 20 % for surprises | 38,000 |

**Flying it: about USD 116 per hour** at 100 hours a year, if you maintain it yourself, use road petrol, keep it on a trailer and insure only the damage you may cause to others. At 50 hours a year it is about 158.

![Cost per flight hour](figures/cost-per-hour.svg)

**Building time.** Our estimate for the original design is 5,000 to 7,000 hours. Reported times for a plans-built aircraft are 3,000 to 5,000 hours, and for a kit 500 to 2,000.

| Hours you can give each week | Own design | Plans | Kit |
|---|---|---|---|
| 10 | 10 to 14 years | 6 to 10 years | 1 to 4 years |
| 20 | 5 to 7 years | 3 to 5 years | 6 months to 2 years |

**Cheaper ways to fly the same places:** used Lake amphibians were advertised at about USD 87,000 to 115,000, and a share in one costs less. A Bearhawk four-seat kit was USD 49,000 in 2021, without engine or floats, and its 2.95 m cabin should allow two people to sleep.

## 11. The phases, and when to stop

Each phase answers the biggest open question for the least money. At each gate there are three honest answers: go on, change, or stop. Stopping at a gate is a result and not a failure.

### Phase 0: Decide (3 months, under USD 1,500)

Fly in an amphibian. Join the homebuilders' association. Answer the questions in section 15. Pick the country. Find an aircraft engineer willing to look at the concept.

**Gate 0:** the mission fits on one page, you can name the country and its rules, and you have at least 8 free hours a week.

### Phase 1: Prove the shape small (9 to 12 months, USD 2,000 to 8,000)

- **Cabin mock-up** in wood and cardboard, full size. Two people enter, sleep, and get out in the dark.
- **Quarter-scale model** of 14.4 kg and 3.0 m span. It floats, is towed, then flies from land and water by radio control. A model this size may need permission, so ask a model-flying club first. At this scale the stall should be near 19 kt.
- **Test pieces**: three small panels of the hull material, loaded until they break, and one keel-shoe sample pulled over grass, sand and snow.
- **Version B1 of the design**: strut-braced wing, updated weights, an engineer's first reading.

**Gate 1, the big decision.** Go on with your own design only if all of these are true:

- the model gets off the water without bouncing, stalls gently and behaves when power is cut
- it floats level at every loading, and with a compartment flooded
- repeated wheels-down water landings of the model have shown how often it flips, and a way to prevent it
- the weight estimate is still at most 920 kg with its 8 % margin unused
- the engineer found nothing that stops the project
- you worked at least 8 hours a week in the last three months, and enjoyed it.

If not, choose the bush plane on floats, buy a used amphibian, or stop.

### Phase 2: Design it properly (12 to 24 months, USD 10,000 to 25,000)

Loads, structure, a full computer model of every part, systems, and a safety analysis. Two written quotes for each expensive item. A sled test of the shoe at true weight and speed. First contact with the authority.

**Gate 2:** the engineer signs a written review, the parts list weighs no more than planned, the authority has answered in writing, and the money for Phase 3 is there.

### Phase 3: Build the risky parts first (12 months, USD 25,000 to 45,000)

A full-size section of the hull. A piece of the main wing beam, loaded to 1.5 times the highest expected load. One landing-gear leg, dropped and then cycled 200 times in salt spray. The engine and propeller on a stand, on a hot day.

**Gate 3:** every part passed, its weight is within 10 % of plan, and the money for the rest is secured. Buy the engine only now.

### Phase 4: Build the aircraft (3 to 8 years, about USD 150,000)

Hull, wing, tail, systems, engine, in that order. Weigh each part. Have each closed structure inspected before it is closed. Finish with a static load test of wing and tail and a flooding test in calm water.

**Gate 4:** inspections signed, weight and balance measured, load test passed, test pilot chosen.

### Phase 5: Test it (6 to 12 months, about USD 10,000)

Slow taxi, fast taxi, first flight from a long runway, slow flight and stalls at height, then grass, calm water, waves, and snow last. Record everything.

**Gate 5:** measured numbers replace every estimate in this plan. Only then does a passenger come aboard, and only then does the word *verified* appear.

## 12. The first 90 days

| Weeks | Do this | Done when |
|---|---|---|
| 1 | Answer the questions in section 15 | The answers are in the [decision log](registers/decisions.md) |
| 1-2 | Weigh yourself, your usual passenger and your camping bags | Real numbers replace the 220 kg assumption |
| 1-3 | Join the homebuilders' association and visit one workshop | You have spoken to someone who finished an aircraft |
| 2-6 | Take two lessons in an amphibian or floatplane | You have felt a water take-off, a crosswind and docking |
| 3-6 | Build the cabin mock-up | Two people slept in it for a night |
| 4-6 | Write to three engineers and to the authority | One engineer agrees to a first reading |
| 5-8 | Make the first foam-and-glass panel and break it | You know if you like the work, and what it weighs |
| 6-12 | Build a small simple float model, then start the quarter-scale one | The small one floats level and planes when towed |
| 10-12 | Visit or video-call an owner of a Coot, Osprey or SeaRey | You have a list of what they would do differently |
| 13 | Hold Gate 0 | Go on, change or stop, in writing |

Do not buy an engine, a propeller or full-size materials in this period.

## 13. What changed from the first dossier

| The dossier said | The plan now says | Why |
|---|---|---|
| Land and water without adding parts, but also swappable gear and four variants | One aircraft, one configuration | The two ideas contradict each other. One set of parts is lighter and safer. |
| Cover image with tundra tyres and a nose propeller | Hull, side floats, rear propeller | The aircraft in the image cannot use water. |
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
| Engine type | Proposed: turbocharged piston engine on road petrol |
| Ownership model | Decided: personal, self-built, not for sale |
| Limit for AI | Proposed: may warn and record, never control |

Of its "first 10 actions", this repository now contains first versions of the mission, payload, weight budget, engine comparison, layout study, risk register and cost model. Still open are the country, the main operating area, and the formal review at Gate 1.

## 14. How far to trust these numbers

**Checked against five real aircraft.** The model predicts land take-off runs within about 15 % and water runs within 15 % for the ICON A5 and the Lake. For the SeaRey it is 68 % too long, which we believe comes from an optimistic brochure figure. It over-predicts the climb of the two Cessnas by 15 to 22 %, so the ranges in section 2 use a lower climb.

**What it cannot see:** stability and control in detail, bouncing on the water, spray, waves, strength, vibration, engine cooling, and how the aircraft feels to fly. That is why models, test pieces and an engineer come before any full-size part.

**The weakest assumptions:** hull and gear weight, hull drag, how well a rear propeller works behind this cabin, and friction on snow. Each has a planned test. All are listed in the [assumptions register](registers/assumptions.csv), which the model writes itself.

**Research limit:** web pages could not be opened during this study, only search summaries of them. Check the original before relying on any quoted figure.

## 15. Questions only you can answer

1. **Which country** will the aircraft be registered and flown in?
2. **What do you and your usual passenger weigh,** with clothes, and how tall are you both? Each kilogram counts almost three times.
3. **What can you spend** in total, and per year?
4. **How many hours a week,** and do you have a dry workshop of at least 10 by 6 m?
5. **Do you fly already?** Have you built anything in wood, composite or metal?
6. **Where will you fly most:** sea or lakes, high mountains, snow each winter?
7. **What matters more:** flying in a few years, or creating your own design?

## 16. Name and sharing

**Name.** For a private aircraft, any name works. Names only need a legal check if something is ever sold. Three things to know about your ideas: *Explorer* and *Ranger* are already used by other aircraft, *Frontier* by a kit, and *V-01* looks like *V-1*, the flying bomb. *Nomad* is also a known Australian aircraft with a poor safety record. Two suggestions that we did not find on an aircraft: **Cairn**, the pile of stones that marks a path, the same word in English and French, and **Portage**, carrying a boat over land between two waters.

**Sharing.** This repository is public. Its AGPL licence was written for software, so drawings and documents may need another one before others use them. Until Gate 5, keep the warning at the top: a stranger could try to build from unfinished drawings.

## Words used here

- **Amphibian**: an aircraft that uses land and water.
- **Empty weight, useful load**: the aircraft alone; and everything you put into it, fuel included.
- **Hull**: the boat-shaped belly. The **step** is a notch in it that lets it break free of the water. The **keel** is its lowest line.
- **Knot (kt), nautical mile (nm)**: 1.85 km/h and 1.85 km.
- **Planing**: skimming on top of the water, like a speedboat.
- **Reverse**: turning the propeller blades to push air forward and slow down.
- **Stall**: when the wing flies too slowly and stops lifting. Stall speed is the slowest flying speed.
- **STOL**: short take-off and landing.
- **Tractor, pusher**: a propeller in front, pulling; a propeller behind, pushing.

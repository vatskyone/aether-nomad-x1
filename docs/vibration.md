# Shaking from engine and propeller

Portage, 26 December 2026. **A first calculation, not a proof.** Every number is an *estimate* from `analysis/concept/vibration.py`, for the parts as they are drawn. An engineer has to check it. The measurements at the end matter more than this page.

## In short

- **The first engine rubbers were far too small.** The propeller would have sagged by about 31 mm at rest and 131 mm in a 4.2 G pull-up. Now a ring with four larger rubbers, slanted by 30 degrees, carries the engine: 9 mm and 39 mm. The builder lifts the engine by those 9 mm when it goes in.
- **Cruise looks calm.** Only about 2 % of the firing beat gets through to the airframe at 2,400 rpm.
- **On the ground, one range of engine speeds is bad,** from about 950 to 1,750 rpm. There the body can swing along with the engine. Pass through it, do not stay in it.
- **The exhaust would have cracked.** One end was fixed to the engine, which moves, and the other to the belly, which does not. It now has a ball joint and a rubber hanger.
- **The propeller needs a yes in writing from its maker** for this exact engine, ignition and exhaust. I cannot calculate that.
- Price: about 1.6 kg on either version. The cabin keeps its shape.

## Where the shaking comes from

The engine fires twice in every turn. That is the main beat: 80 times per second at 2,400 rpm. A cylinder that fires a little weaker than the others adds slower beats, one per turn and one every two turns. So does a propeller out of balance.

Everything has its own beat too, like a guitar string. Where the two meet, small pushes add up to a large swing.

I tested the method on a [Cessna 172 engine that NASA measured and calculated](https://ntrs.nasa.gov/api/citations/19810017230/downloads/19810017230.pdf). The report does not print where the rubbers sit, so I fitted that to one set of rubbers and then predicted another. The six beats come out within 14 %.

## The engine on its rubbers

| | First drawing | Now |
|---|---|---|
| Propeller sags at rest | 31 mm | 9 mm |
| Propeller sags in a 4.2 G pull-up | 131 mm | 39 mm |
| Exhaust pipe at the belly moves at full power | 16 mm | 13 mm |
| Exhaust pipe at the belly, hard start or stop | 40 mm | 34 mm |

- This shape is the [usual one for many engines of this family](https://www.generalaviationnews.com/2019/10/09/will-this-mount-fit-my-engine), but not for all. **The engine case decides which mount fits, so check that before you buy a used engine.** The O-320-D1A has it.
- I found no stiffness figures for the bought rubbers. My calculation needs 1,000 N per mm along each rubber and 100 N per mm across, when loaded slowly. Ask the maker.
- The engine moves, so everything around it needs room. I moved the engine on paper through full power, a hard start and stop, a 4.2 G pull-up, a push down and a push sideways. In the drawing the air walls, the front drum, the oil cooler and one exhaust pipe came too close, and I moved them. Now no metal touches in any of these cases. The tightest places keep less than 3 mm in the hardest cases, so look for rub marks after the first runs.
- Hoses, cables and wires between engine and body need a loose bend of about 4 cm. The fuel line there must be a fire-proof hose, not a stiff pipe.
- The oil cooler hung on a thin sheet wall. It now has an arm to the engine.

## The frame

| Engine speed | Hours until the most shaken weld is used up |
|---|---|
| 780 to 860 rpm, idle and taxi | 71 |
| 1,000 to 1,150 rpm | 1 |
| 1,300 to 1,750 rpm | 2 |
| 1,800 to 2,000 rpm, ground checks | 1,306 |
| 2,050 to 2,150 rpm | 63 |
| 2,200 to 2,700 rpm, flying | 854 |

**Read this table with care.** It has a factor of 8 on top, like the [wear study](fatigue.md). It also counts bags, people and the parachute as if they were bolted on hard, and that is not true: they soak up a lot of shaking. So the hours are probably too low, and the speeds can be off by a fifth. It is good for one thing: it shows which speeds to look at first.

But it does not clear the frame either. 10,000 flights mean about 2,600 hours in cruise, far more than the 854 in the table. One minute of engine check before each of them adds up to about 170 hours, well below the 1,306 for that speed. **One lighter part moves these numbers a lot.** In [the big check of the drawing](audit-b3.md) seven crossing tubes were joined, as they are in reality. That alone cut the hours in flight from 1,055 to 98. The [thicker tubes for harder landings](landing-controls-turbo.md) raised them to 854. Before the [parachute was lighter](lighter-b3.md#bought-wheels-and-parachute) the same table said 1,519 hours for the ground checks and 19 at 2,050 to 2,150 rpm. So choose the speed for the engine check only after measuring.

The bars under the parachute, the seat bars and a tail upright shake most. I tried thicker bars under the parachute, twice. With the best one the table says 381 hours in flight, and then the next bar is the weak one. So I did not add steel on a guess. The frame has to be measured with the engine running.

**An engine bolted down without rubber** would use up the welds within an hour at most speeds. So check the rubbers at every yearly inspection.

## The propeller

- **Slow bending of the blades** meets the firing beat somewhere between 590 and 840 rpm, close to idle. Above that, up to 2,700 rpm, the firing beat stays clear of the first two bending beats of the blade. Weaker, faster beats do meet the second one.
- A wooden core helps, because wood soaks up shaking better than metal.
- **Electronic ignition and a tuned exhaust can make it worse.** Hartzell, another maker, [writes this about its metal propellers](https://www.vansaircraft.com/wp-content/uploads/2019/01/Hartzell_c2yk.pdf) and forbids some engine speeds for them. This engine has both. So ask the maker of the chosen propeller before you buy either.
- Have the propeller balanced on the running engine. The FAA describes how in [AC 20-37E](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_20-37E_Ed_Upd.pdf). My aim is 0.07 inch per second or less.
- Check the engine speed gauge against a second one. The FAA warns about [wrong gauges and forbidden speeds](https://www.faa.gov/sites/faa.gov/files/2022-11/AC20-66B.pdf).

## Struts and wires

| Part | Swings by itself | Firing beat meets it at |
|---|---|---|
| Front wing strut, half | 60 times per second | 1,800 rpm |
| Rear wing strut, half | 43 | 1,300 rpm |
| Tail strut, first drawing | 82 | 2,460 rpm, in cruise |
| Tail strut, now | 106 | 3,170 rpm, never |
| Tail wire, pulled with 1,400 N | 50 | 1,500 rpm |

- The tail struts are now thicker tubes with a thinner wall, at the same weight.
- **Tune the tail wires like a guitar string.** Pluck each one and turn it until it hums at 50 beats per second. A tuning app on a phone shows it. With 900 N of pull they would hum at 40, and that meets the turning speed of the propeller in cruise.
- The longest thin tubes of the frame may hum at engine speeds up to about 2,500 rpm. Touch them all during a ground run. A clip or a dab of rubber stops one that buzzes.

## To test before the first flight

| Test | Pass |
|---|---|
| Written answer from the propeller maker | Yes for this engine, ignition, pistons and exhaust, with any forbidden speeds |
| Tie the aircraft down and run slowly from idle to full power, with shake sensors at engine, seat, dashboard and tail | Bad speeds are known, and marked on the gauge |
| Stretch gauges on the parachute bar, a seat bar and a tail upright in the same run | Less than 10 MPa of swing at every speed you use for long |
| Propeller balance | 0.07 inch per second or less |
| Look for rub marks after the first hour, at 10 hours and at 25 hours | None |
| Exhaust ball joint | Moves by hand when cold, no cracks |

## Not covered

- Twisting of the crankshaft and the propeller blades. Only the makers can judge that.
- Air pushed against the windscreen and tail by the propeller blades.
- Skins, fairings and the engine cover, which can buzz and crack at their screws.
- Floats, and B3-X.

# Lighter B3, and the study of slats

Portage, 23 December 2026. Every number is our own *estimate* from hand formulas. An aircraft engineer has to redo the strength work before anyone cuts material.

## The result

**These changes brought B3 from 652 to 636 kg. With the [calculated steel frame](steel-frame.md), the [calculated joints](joints.md) and the changes from the [handling study](handling.md) and the newest parts with their thinner windows it is now 671 kg empty, at 980 kg full weight, and meets all limits in 96 % of 4,000 random cases.** The aim was 95, so there is little to spare, and it depends on the small fins on the wing. The limits cover performance and useful load. They say nothing about strength, handling or cost.

B3 Plus uses the same parts and weighs 681 kg. With two people and 40 kg of bags it now flies about 1,047 nm, a little over the aim of 1,000. Coming out 20 kg too heavy would leave about 921 nm. The 95 of 100 is reached by B3 only. B3 Plus meets all limits in 90 % of cases at 980 kg and 39 % at 1,045 kg.

| Change, for both models | Weight |
|---|---|
| Wing beams with bought carbon rods at the edges and a birch plywood web | -12.3 kg |
| Wing struts from aluminium tubes | -3.5 kg |
| Door shells with carbon instead of glass fibre | -1.6 kg |
| Teardrop tails of light foam behind the wing struts | +2.8 kg |

With the usual 8 % margin that is -16 kg.

## Wing beams with carbon rods

Each beam is now a thin birch plywood web between two spruce strips, with bought square carbon rods glued along the top and bottom edges. The outside size stays the same, so ribs, steel plates and fabric do not change.

| Used part of the strength at the breaking load (4.4 G times 1.5) | Front | Rear |
|---|---|---|
| Carbon rods, at a third of the strength makers quote | 67 % | 69 % |
| Spruce strips | 68 % | 67 % |
| Plywood web | 81 % | 71 % |
| Stiffness against the old beam | 1.4 times | 1.2 times |

The limit for the web comes from [NACA report 344](https://ntrs.nasa.gov/api/citations/19930091413/downloads/19930091413.pdf), which tested such webs: about 15 MPa for birch with the grain at 45 degrees and stiffeners as far apart as our ribs. For the rods, [one supplier quotes 1,900 MPa](https://www.tapplastics.com/image/pdf/Pultruded_Carbon_Rods__Tubes.pdf) in compression; 630 is used here.

**This gives up one safety net.** The old beam could carry the highest flight load on wood alone. The new one cannot. On paper up to three of the nine rods on an edge may come loose and the beam still holds the breaking load, but not all of them. So the rules are:

1. Build one full-size test beam with its bolt blocks and load it until it breaks.
2. Glue the rods one by one, keep a test piece of every glue batch and break it.
3. Load every finished beam to the highest flight load before it goes into a wing.

## Struts

Aluminium tubes, 50.8 x 1.65 mm in front and 38.1 x 1.65 mm behind, replace steel. These are common US sizes. A steel end is [held by three to five bolts](joints.md) in each tube. At 1.5 times the hardest load they use 73 % of their strength against bending when pushed and 63 % when pulled. Aluminium tires with repeated load, so the bolt holes need regular checks.

**A mistake found on the way: the struts were drawn as bare round tubes.** The range had been calculated with little strut drag, as if they were teardrop-shaped. Bare tubes would add about 0.6 m² of drag and nearly double the total. Teardrop tails of light foam are now drawn behind all struts. Their weight and a bit more drag are in the numbers. They are not optional.

## Slats

A slat is a small extra wing along the front edge. It lets the wing fly slower with the nose higher. [NACA report 427](https://ntrs.nasa.gov/citations/19930091501) measured a wing with a flap: a fixed slot raised the highest lift by 12 % and moved it from 12 to 19 degrees of angle. It also raised the smallest drag of the wing by more than half.

**That angle is the catch.** Parked on its tail wheel, B3 stands at about 13 degrees. On the ground it cannot reach most of the extra lift.

| | Weight | Stall, full weight | Take-off, full | Two people, no bags | Fast cruise | Range, full bags |
|---|---|---|---|---|---|---|
| No slats | +0 kg | 36.8 kt | 430 ft | 324 ft | 112 kt | 514 nm |
| Fixed slats | +10 kg | 35.0 kt | 399 ft | 307 ft | 104 kt | 449 nm |
| Fixed slats and longer legs | +14 kg | 35.0 kt | 370 ft | 286 ft | 104 kt | 448 nm |
| Slats that slide out by themselves | +15 kg | 35.0 kt | 395 ft | 310 ft | 110 kt | 500 nm |

**Recommendation: no slats.** They shorten the run by 18 to 36 ft and slow the stall by about 2 kt. In return fixed slats cost about 8 kt and 66 nm, and only 72 of 100 cases would meet all limits. Slats that slide out by themselves cost less speed, but their weight brings the 100 cases down to 85 (both counted before the heavier steel frame, so now it is fewer), and they can stick, freeze or open on one side only. Owners see the same: [removing fixed slats from a CH 750](https://zenith.aero/forum/topics/half-slats) gave several knots.

The small vortex fins already planned on the wing do part of the same job for almost no weight. If a gentler stall is wanted after the first flights, fixed slots only in front of the ailerons are the next thing to study.

Slats would be good for one thing: a special short-field aircraft with longer legs, where nobody minds slow cruise.

## Take-off runs, corrected

Runs on short grass at sea level, in feet. **The earlier table was too hopeful about slats,** because it ignored the angle on the ground. It gave 107 ft for two people in the best case. The better number is about 134 ft.

| Load | Today | Turbo, 190 hp | Today, 10 kt wind | Slats, no wind | Turbo, slats, 10 kt wind, expert pilot |
|---|---|---|---|---|---|
| Full weight, 980 kg | 430 | 375 | 278 | 399 | 172 |
| Two people, no bags, 60 L | 324 | 302 | 202 | 307 | 138 |
| Tall pilot alone, 40 L | 277 | 261 | 169 | 262 | 119 |
| Light pilot alone, 25 L | 243 | 231 | 146 | 231 | 104 |

## Where else weight can go

| Idea | Could save | Advice |
|---|---|---|
| Firewall from thin titanium sheet | 1 kg | Done on paper, 24 December 2026 |
| Steel frame | none | Done: the calculation made it about 22 kg heavier. See [the steel frame](steel-frame.md) |
| Wheel arms, after the drop test | 2 to 4 kg | Only after the test |
| Ribs with foam cores | 2 to 3 kg | Later, with test pieces. Plywood ribs are easier to repair |
| Smaller screen, fewer round dials | 1 to 2 kg | Your choice. Less backup if the screen fails |
| Steps and antenna taken off for a trip | 5 kg | Free, takes a minute |
| Thinner wing nose | 2 to 3 kg | No. It takes stones and hail |
| Aluminium foot steps | 1 kg | No. A heavy step loads the thin legs almost to their limit |
| Smaller tyres | 8 to 10 kg | No, only for a paved-strip version. Balloon tyres are the point of this aircraft |
| No rescue parachute | about 30 kg | No. It would have to be replaced by other safety, so it is not a free gain |

## Cost

No quotes yet. My estimate is about 2,400 dollars more, with reserve, for rods, tubes, carbon cloth and one test beam. That makes about 164,000 dollars for the likely build and 116,000 for the thrifty one.

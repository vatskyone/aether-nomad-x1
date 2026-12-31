# Wear from many landings: which seams crack first

Portage, 25 December 2026, calculated again on 31 December for the [longer legs and the stronger frame](landing-controls-turbo.md). **A first calculation, not a proof.** Every number is an *estimate* from `analysis/concept/fatigue.py`. An aircraft engineer has to check it before anyone flies with it.

Metal can crack after thousands of small loads, even when each one is far below what it can hold once. Engineers call this fatigue. This page asks: which seams crack first, after about how many landings, and what helps?

## In short

- **The wheel axle and the seams around the main wheels wear first.** With ordinary seams everywhere, the weakest one lasts about 1,900 landings. That is a middle estimate: half crack earlier, half later.
- **Rolling over rough ground does most of the wear,** not the landings themselves. The hard landing is rare, the bumps come by the hundred.
- **Three small changes are now drawn:** seams that run out long and flat at 107 places (the newest calculation asks for 101 places), an axle without a seam where it bends, and thicker corner plates at one joint. Together they add about 1.7 kg and bring the weakest place to about 9,400 landings. At 300 landings a year that is 31 years.
- **A small crack somewhere will still come earlier than that.** There are hundreds of seams, and the unluckiest one goes first: after about 900 landings with ordinary seams, about 2,200 as drawn now. So regular checks are part of the design.
- Bolts, wing struts and wooden wing beams are not the problem in this estimate. They come out at more than a million landings.

## Where to look

![Side view of the steel frame with eleven numbered places](figures/fatigue-map.svg)

| | Place | Ordinary seams, landings | As drawn now | What wears it most |
|---|---|---|---|---|
| 1 | Wheel arms: axle, and the seam at the damper eye | 1,900 | 10,800 | Rolling |
| 2 | Rear wing mount and roof | 2,600 | 9,400 | Ailerons, rolling |
| 3 | Mount of the wheel damper | 3,800 | 10,500 | Rolling, gusts |
| 4 | Tail and tail wheel mount | 4,300 | 10,500 | Rudder and elevator |
| 5 | Front corners below the engine | 4,300 | 10,100 | Rolling, turns |
| 6 | Lugs of the wheel arms | 4,400 | 11,400 | Rolling |
| 7 | Side of the baggage room | 4,800 | 10,400 | Gusts, rolling |
| 8 | Foot of the wing struts, rear door post | 6,700 | 10,000 | Rolling |
| 9 | Windscreen posts, front wing mount | 6,800 | 10,000 | Rolling, turns |
| 10 | Leg of the tail wheel | 8,600 | 34,200 | Rolling, stones |
| 11 | Engine mount | 38,400 | 38,400 | Gusts |

A landing here means a whole flight: taxi, take-off, 20 minutes in the air, one landing.

## The three changes

1. **Long, flat seams.** A crack starts at the small step where the seam meets the tube. In [tests on welded 4130 aircraft tube](https://ntrs.nasa.gov/citations/19930081881), six pieces with a long, flat run-out lasted about 14 times as long as ordinary seams. I count on 4 times only. It costs filler metal and time, and it needs practice on test pieces.
2. **No seam on the axle where it bends.** The axle is now a part of its own. It slides 84 mm deep into a collar on the wheel arm, and an 8 mm bolt across its inner end holds it. The axle hardly bends there. The collar is 28 mm longer than before, which halves the pressure between the two, to about 77 N on each square millimetre. The axle can also be replaced after a hard hit. How a hardened axle rubs in its collar is a guess so far.
3. **Thicker corner plates** at the foot of the rear wing brace, one size up on both sides, and one extra plate at the lowest front corner on each side.

They are in the 3D models of B3 and B3 Plus and in the weight list. The long seams are shown in copper colour. In tight corners there is no room for the full width, so a few seams are narrower there. A welder has to say which ones can be done.

**B3 Plus** is heavier. With the same changes its weakest place comes to about 8,300 landings.

## How the use of the aircraft changes it

| Use | Weakest place with ordinary seams, landings |
|---|---|
| As planned: one landing in three on rough ground | 1,900 |
| Only smooth ground | 3,200 |
| Only rough ground | 1,000 |
| Every landing 25 % harder | 1,900 |

So roll slowly over rough ground, let some air out of the big tyres where the tyre maker allows it, and lift the wheels off early.

## A plan for the checks

- **First check of all places on the list:** after 250 landings. The first small crack anywhere is expected after about 2,200, and US guidance [divides a calculated life by 8](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_23-13A.pdf). It gives that number for aluminium, so an engineer has to agree on it for steel.
- **After that:** at every yearly check, or every 250 landings, whichever comes first. A landing on rough ground counts twice.
- **At once** after a hard landing, a sideways slide or a hit on a rock.
- **How:** clean the seam, use a strong light and a magnifier. Where the paint shows a line, take the paint off and use a dye kit for cracks.
- **A crack means no flying** until it is repaired. Do not weld over it: grind it out first, or replace the tube. The wheel arms need hardening again after welding.
- **Make the places reachable.** Several sit behind panels or fabric. They need small covers, and this list belongs in the logbook.

I have not calculated how fast a crack grows. So these times are a starting point, not a promise.

## How it was done

- **A life of bush flying** was written down as events for each landing. Landing hardness, taxi bumps, gusts and turns follow the [US guidance for small aircraft](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_23-13A.pdf). The share of rough ground, the stones, the brakes and the turns are my own guesses.
- **Stress** at 720 tube ends and at 352 places where one tube presses on the wall of another comes from the model of the [steel frame](steel-frame.md), and the same for the wheel arms, bolts and struts.
- **How much a seam stands** comes from 62 tests on welded 4130 tube of 25 mm from 1948. Bolts and corners follow the [European rules for steel](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1993.1.9.2005-1.pdf), wood the [Wood Handbook](https://research.fs.usda.gov/download/treesearch/62244.pdf).
- **The hidden margin and the hidden doubt.** The tests used old welding methods and a flat plate. Our tubes are partly thinner than the tested ones, and [thin welded tubes last less](https://infoscience.epfl.ch/record/116055/files/MashiriZhao%20etal%20%20Size%20Effect%20Structural%20Stabilityand%20Dynamics%20Journal.pdf). I took off a part for that.

**How sure is it?** The order of the list is more certain than the numbers. The real landings could be two to three times fewer or more. In four of five runs with random scatter, the first small crack came between 300 and 2,500 landings with ordinary seams, and between 900 and 5,900 as drawn now.

## What it does not cover

- Rust. It starts cracks early, so the inside of the tubes needs oil and the outside paint.
- Shaking from the engine. If the rubber mounts let through a tenth, the stress is small. That has to be measured on the running engine.
- Shaking of the tail in the propeller wind.
- B3 on floats. Waves are a different kind of load.
- Bad seams, scratches and repairs.

## Next steps

1. An engineer checks the list and the factor of 8.
2. Weld six test corners, three ordinary and three long and flat, and shake them until they crack. That tells more than any calculation.
3. Glue strain gauges to places 1, 2 and 4 for the first taxi tests on rough ground.

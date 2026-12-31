# The steel frame, calculated

Portage, 24 December 2026, sized again on 31 December for [harder landings](landing-controls-turbo.md). **A first sizing by our own program, not a proof.** Every number is an *estimate* from `analysis/concept/frame.py`. An aircraft engineer has to redo it, and a real frame has to pass a load test, before anyone flies.

## The result

**The frame as first drawn was much too thin.** Its sizes were guesses, and a hard landing would have bent it. The new frame weighs 89.4 kg with plates and weld metal, about 30 kg more than planned. (It was 80 kg before. The [corner plates](joints.md) and the clear view ahead brought the rest.)

| Place in the first drawing | Load against what it can carry |
|---|---|
| Upright beside the damper | up to 36 times too high |
| Brace of the damper mount | 14 times too high |
| Tubes next to the wheel arms | 9 to 15 times too high |

What changed besides thicker tubes:

- **The upper bolt of each damper is now held on both sides.** Before, it stuck out from one plate.
- **The bars under the seats** are 28 mm instead of 16 mm.
- **Tubes now meet in one point** at the strut feet, wheel arms and dampers. A tube that ends beside a corner bends it. In the 3D model a few thin tubes sit 2 to 6 mm beside that point, to clear cables and pipes. The calculation does not count this yet.
- **No tube crosses the view ahead.** An earlier version had two slanted tubes behind the windscreen. The owner asked to remove them. They carried real load: without them, and with nothing in their place, the frame would need about 13 kg more. Now each windscreen post has a second tube beside it, 90 mm further in, joined by two short pieces, with a small brace in each corner. This costs about 5 kg against the slanted tubes.
- **Pad the roof tubes above the seats.** In the 3D model the windscreen posts are more than 45 cm from both heads, but the nearest roof tube is only 16 cm from the pilot's head and 19 cm from the passenger's.
- **The floats need no extra tubes any more.** The frame already covers their loads.

**A cut list exists now.** Every tube with its size, length, ends and bends is in the [cut list](data/b3-frame-cut-list.csv). How it was checked is on the page about [the big check](audit-b3.md).

## How it was done

- The frame is worked out as 360 pieces of tube in 99 groups. Every size is in the list of [one large aircraft supplier](https://www.aircraftspruce.eu/metals---plastics/steel/4130-round-tubing/4130-alloy-steel-round-seamless.html), 16 to 38 mm across. The thinnest walls are 0.7 mm: a dropped tool can dent them, so look at them often.
- 46 load cases. In each one the weights of engine, people, fuel, wing and frame push back, so nothing is held by an imaginary wall.
- Two checks for every tube: at the hardest load in use no joint may bend for good, and at 1.5 times that load nothing may break or fold.
- Steel next to a weld counts with 552 MPa, as in the old US handbook for welded aircraft tubes, not with the 655 MPa of the tube itself.
- A program made the frame lighter step by step until every group was close to its limit.

| Kind of load | What was used |
|---|---|
| Landing on wheels | touch-down at 5.5 m/s at 990 kg: on both wheels, on one, tail low, drifting sideways, one wheel against a rock |
| Flight | pull-up to 4.4 G, slow, fast and rolling, and rough air pushing down |
| Tail | full elevator, full rudder, both together |
| Ground | full brakes, one brake, a sideways slide, tail wheel over a bump, on a hard landing, pulled backwards and pushed from the side |
| Emergency | 9 G forward into the belts, lying on the wing at 3 G, parachute opening at 145 kt with 41 kN, from the maker’s curve |
| Floats | both steps, bows into a wave, sterns first, one float first |

| Result | |
|---|---|
| Tubes alone | 77.9 kg |
| With plates, lugs and weld metal | 91.9 kg |
| Hardest worked tube | 100 % of its limit |
| The whole frame folds at | more than 4 times the load in use, and 1.5 is needed |

**"100 % of its limit" means there is no spare left beyond the usual 1.5 times.** The program was told to go right up to it. An engineer may ask for more in some places.

## Full weight is now 990 kg

B3 weighs 676 kg empty with this frame and all later changes, against 636 before the frame was calculated. At the old full weight of 940 kg it would have lost range and useful load. So the full weight goes up to 980 kg, **with the same forces in the wing.** That means the allowed load is a little lower:

| | Full weight | Highest load | Touch-down the frame is sized for |
|---|---|---|---|
| B3 | 990 kg | 4.2 G | 5.5 m/s |
| B3, when flown at | 940 kg | 4.4 G | 5.6 m/s |
| B3 Plus | 1,045 kg | 3.9 G | 5.3 m/s |

All stay inside your aims of 3.8 to 4.0 G and 4 to 5 m/s. The numbers for performance are in [stronger B3](stronger-b3.md).

## What it does not cover

- **Welds, plates and bolts** have their own calculation now: [welds and bolts](joints.md).
- **Repeated load.** Rough strips shake the frame many thousand times. That has [its own study](fatigue.md).
- **The tail wheel leg** has its own calculation now: [the tail wheel](tail-wheel.md).
- **Heat near the firewall, rust inside the tubes and shrinking from welding.**
- Weights and places of the heavy parts are our own estimates.

## Next steps

1. An aircraft engineer checks the load cases first, then the tubes.
2. Weld and break three test corners: damper mount, wheel arm, strut foot.
3. Load the finished bare frame to the highest load in use before anything is mounted on it.

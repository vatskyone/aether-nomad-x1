# The tail wheel: spring, lock, lock pin and lock lamp

Portage, 24 December 2026, damper and leg made stronger on 31 December. **A first calculation, not a proof.** Every number is an *estimate* from `analysis/concept/tailwheel.py`. An aircraft engineer has to check it, and a real one has to pass drop tests, before anyone flies with it.

## In short

The small tail wheel now has what the big wheels have: a long-travel spring and a damper. It also has two locks:

1. **The leg lock** holds the wheel down. It closes by itself when the wheel comes out.
2. **The lock pin** keeps the wheel straight for take-off and landing. A small lever pulls it out for tight turns on the ground.

A green lamp on the dashboard shows when the leg lock is closed.

It fits B3 and B3 Plus without any change to the cabin or the outside shape. It weighs 10.9 kg in all, 3.4 kg more than the simple leg drawn before.

## How it works

- **The leg** is two flat frames of thin steel tubes, side by side. It swings on one 12 mm bolt in the rear of the frame.
- **Spring and damper.** One unit as long as a large bicycle damper, 267 mm with 89 mm of stroke, but much stronger. It sits inside the tail, out of the mud. The wheel can move up about 17 cm.
- **The leg lock.** A short link joins the damper to the leg. When the wheel is down, the link stands 7 mm past the straight line and rests on a stop. A push on the wheel presses it harder onto the stop, so the wheel cannot fold by itself. A small hook is the second lock.
- **Folding.** A hand winch between the seats, about two turns. The cable first lifts the hook, then opens the link, then lifts the wheel. The rising wheel pulls two small doors shut under it.
- **Lowering.** Lift the catch on the winch. The wheel should fall out by its own weight, and a spring closes the lock.

## The green lamp

- **Two small sealed switches** sit on the stop of the lock. One feels the link, the other the hook. They are wired one after the other, so the lamp lights only when both parts are fully home.
- **They watch the lock itself,** not the winch or the lever.
- **A broken wire, a loose plug, a blown fuse or a dead bulb leaves the lamp dark.** Then treat the wheel as not locked. Pressing the lamp should test the bulb.
- **The one false green to watch for:** if the two wires get crushed together, the lamp stays lit. So it has to go out every time the wheel folds. If it stays lit, do not trust it.
- The wire runs beside the cable of the lock pin, then beside the main cable under the floor. It uses the green lamp that was already planned on the dashboard. Switches, bracket and wire add about 150 g.
- **Keep it away from the flight controls.** The first drawing had the cable tubes of the winch and the lock pin crossing an elevator cable with about 1 mm to spare. They and the new wire now dive under it, and the drawing keeps at least 14 mm to every moving control cable. On the real aircraft each one needs a clip on both sides of that crossing, checked by hand with the stick moved fully both ways.

**If the lamp stays dark before landing:** slow down below 70 knots, wind the wheel up and let it drop again. If it is still dark, land on the main wheels and let the tail down as late and as gently as possible. The skid is meant to take it.

## Numbers

| | |
|---|---|
| Nose-up angle when parked | 12.6 degrees |
| Wheel travel used when parked | 44 mm |
| Wheel travel in a 5.5 m/s landing | 165 mm |
| Highest force on the wheel in that landing | 12.7 kN |
| Highest force on the damper | 28.1 kN |
| Steel leg, hardest worked tube | 98 % of its limit |
| Fork | 92 % of its limit |
| Lock pin | 37 % of its limit |
| Pull on the cable, at most | 230 N, about 5 kg of force on the crank |

"100 % of its limit" already keeps the usual 1.5 times to breaking.

## Why the lock pin

The first idea was a wheel that always turns freely. In the simulator B3 then swung round after small bumps on the landing run. A spring catch was tried next. It let go on rough strips, and five of twelve mountain landings left the strip. With a real pin, all twelve stayed on it. Real tail wheels with a [lock for take-off and landing](https://www.tundratailwheel.com/) are sold for the same reason.

The pin also keeps the wheel straight while it folds. There is little room beside it in the tail.

## Rules for the pilot, for now

- **Lower the wheel only below about 70 knots.** Above about 93 knots the wind should hold it just short of its lock, and the lamp stays dark.
- Look for the green lamp before every landing. Check that it goes out when the wheel folds.
- Lever down before take-off and before folding. Roll a few metres straight until the pin drops in.
- With the lever up, steer with one brake. Keep it for walking speed.

## What is still open

- **The damper.** A bicycle damper is not made for 28 kN. This one has to be made for the load, or come from a motorcycle maker who confirms it.
- **Doors.** With the wheel turned sideways, a very hard bump can press it against the open doors. They would dent.
- **One cable opens both the hook and the lock.** If it jams under tension, both can stay open. It needs slack when the wheel is down. The lamp should show such a jam, but it does not free it.
- **If the pin's cable jams,** the wheel turns freely and the aircraft can swing round on landing. The lever needs a clear “straight” mark, checked before every landing.
- **Fingers.** The doors and the link can pinch when somebody turns the winch. Nobody may stand at the tail then.
- **Mud and ice** in the hook, the link, the pin and the two switches. The switches need a dirt test of their own, and their spring force and position are first guesses.
- **Repeated load** is only [estimated](fatigue.md), at about 6,400 landings.
- **The weld seams of the leg** are not sized one by one.
- **If the wheel stays up,** a steel skid under the tail is meant to take the landing.

## Next steps

1. An engineer checks the leg, the lock and the frame around the hinge.
2. Build one leg with its lock on a test stand. Drop it from 1 m with the real load.
3. Fold it 500 times, clean and then with mud.

## The frame got lighter

The new hinge and damper are now part of the [steel frame](steel-frame.md) calculation, with four braces at the hinge. All tube sizes were searched again. The frame weighs 80 kg instead of 83, still within its limits. Part of that comes from sizing the four slanted tubes along the tail one by one, not all alike. The firewall changes from stainless steel to thin titanium sheet, which should save another kilogram. Together that pays for the new tail wheel: **B3 stays at 676 kg empty.**

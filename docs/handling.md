# Handling: does it fly straight, and could it shake itself apart?

Portage, 25 December 2026. **A first calculation, not a proof.** Every number is an *estimate* from `analysis/concept/handling.py` and `analysis/concept/flutter.py`, for the aircraft as it is drawn. An aircraft engineer has to check it, and several tests below have to pass, before anyone flies.

Earlier pages used planned values for balance and tail size. This one uses the parts in the 3D model.

## In short

- **The aircraft drawn before had two serious faults.** Wing and tail could have started to shake below the top design speed of 145 kt, and the cables of the ailerons gave way so much that little roll control was left in fast flight. No earlier check had looked for either.
- **Both are changed in the drawing now,** for about 2 kg in all. That is little because a lighter battery and a lighter stick pay for most of it.
- **On wheels, balance and controls come out within the limits** I set, some of them narrowly. **On floats it needs more fin area** than planned.
- **The spin estimate is outside the range of its source.** So no spins on purpose, and none are planned.
- **There is now a second way out** if the aircraft lies on its back. It is a proposal that has to be tried in a mock-up.

## Shaking: flutter

Above a certain speed, air can make a wing or tail swing by itself, harder with every swing. Engineers call it flutter. It can break an aircraft within seconds. The fix is stiffness, and weight in front of the hinges of the moving surfaces.

The aircraft should never fly faster than 130 kt, and the parts are designed for 145 kt. I want no flutter below that, whichever guess I change, and aim for 174 kt (20 % more).

| Speed at which shaking could start | First drawing | As drawn now |
|---|---|---|
| Wing with ailerons, as calculated | 125 kt | 171 kt |
| Wing, worst of the changed guesses | about 30 kt | 152 kt |
| Tail, as calculated | 74 kt | 173 kt |
| Tail, worst of the changed guesses | not run | 149 kt |

The changed guesses are: less natural damping, a fifth more air force, a quarter less stiffness, and flight at 3,000 m. **The aim of 174 kt is just missed, by 1 to 3 kt.** The margin over 145 kt is small in the worst case.

A second, older rule gives a similar picture. The [British report 45](https://cdn.biplaneforum.com/attach/60/60239-Simplified-Flutter-Criteria-for-Pers-Acft.pdf) from 1955 asks for a certain stiffness against twisting. The first wing met it up to 55 kt only, the new one up to 157 kt.

What changed:

1. **The nose of the outer wing is a closed tube.** Strips of thin foam with carbon cloth join the hard nose to the front spar. A closed tube is hard to twist, an open one is not. This is needed only outside the wing struts, on the outer 3.4 m of each side.
2. **Balance weights** of lead ahead of the hinges: 1.2 kg in each aileron, 0.7 kg in each elevator, 1.65 kg in the rudder. Without the ones in the ailerons the wing would come down to 60 kt.
3. **Carbon rods in the tailplane** and a steel bar under the front of the fin.
4. **A lighter rudder,** which then needs less lead.

## Ailerons that do what the stick says

The first drawing moved the aileron cables on a very short lever. Short levers mean high forces, and cables stretch.

| Part of the roll control left with full stick | First drawing | As drawn now |
|---|---|---|
| At 45 kt | 30 % | 95 % |
| At 90 kt | 1 % | 80 % |

The stick now turns a wheel under the floor, 196 mm across at the cable, and a wheel of the same size turns in each wing. The cables move about 15 cm from side to side instead of a few. The wheel in the wing adds nothing to the outside shape.

## How it should fly

| | Now | Wanted |
|---|---|---|
| Balance margin of B3, worst to best loading | 7.5 to 11.0 % | at least 5 % |
| The same for B3 Plus | 7.2 to 10.9 % | at least 5 % |
| Centre of mass behind the wheels, tail up | 20.1 to 24.0 degrees | at least 16 |
| Straightens itself in side wind (weathercock value) | 0.051 | 0.050 |
| Highest steady side wind for landing | about 18 kt | - |
| Rolls from 30 degrees one side to 30 the other at 45 kt | 2.3 s | [5 s](https://www.risingup.com/fars/info/part23-157-FAR.shtml) |
| Elevator used in the landing flare | 41 to 59 % | below 100 % |

- **Moving the battery forward brought the balance back.** It is now a 2.3 kg lithium type behind the firewall, of the class of the [EarthX ETX900](https://aircraftspruce.com/catalog/pnpages/11-20169.php). It is sold for experimental aircraft only. Whether it starts a cold engine has to be tested. This replaces the plan to put it behind the cabin.
- **Small tabs make fast rolls lighter.** Each aileron now has a tab on its back edge, 1.2 m long. A rod from the wing moves it the other way, about half as far, and the air on the tab helps the hand. Full stick at 90 kt takes about 32 kg of push instead of 54, somewhere between 23 and 41 because the slow air at the back edge is hard to predict. With one normal push of 14 kg the roll takes about 3.0 s instead of 4.7. The price is about 0.8 kg and an eighth of the roll control. The tab may have almost no play, at most [0.7 mm at its back edge](locks.md), because a loose tab can shake. If flight tests find the stick too light, a shorter lever on the tab makes it heavier.
- **The side wind value is a calculation for a steady wind.** Gusts and the ground roll come on top. Start with 8 to 10 kt and go up in steps.
- **On floats** the fin is too small. See [version B3-S](version-b3s.md).

## Spins

[NACA report TN 1329](https://ntrs.nasa.gov/api/citations/19930082166/downloads/19930082166.pdf) lists which small aircraft came out of a spin in a spin tunnel. By its method the tail scores about 72 against 50 needed. **That does not settle it:** Portage lies outside the range of its charts, and a [later NASA study](https://ntrs.nasa.gov/api/citations/19720005341/downloads/19720005341.pdf) found that the tail alone does not decide. So: no spins on purpose, and stalls only high up and later in the test programme. A flying scale model would tell more.

## Out of the aircraft when it lies on its back

Aircraft like this can tip over in soft ground or water. Upside down, it rests on the wing tips, the top of the fin and the nose. In this estimate the doors then have 42 to 56 cm of free space, and 23 to 34 cm if the parts below are crushed. That can be too little for a normal door.

The proposal, drawn in both models:

1. **The door comes off.** A red lever beside each door turns the hinge shaft so that the door drops off its hinges.
2. **The door window comes out.** A red ring pulls a cord out of its rubber frame. The opening is about 65 x 39 cm. The US rule for small aircraft asks for [48 x 66 cm](https://www.risingup.com/fars/info/part23-807-FAR.shtml), so this is a spare way, not a full one.
3. **A tool between the seats** cuts belts and breaks panes. Hold on with one hand before you cut the belt.

**Not solved until tried.** Build the mock-up so that it can be turned over, with a soft floor and helpers, and time how long people of 160 and 196 cm need.

## What has to be tested

| Test | What it must show |
|---|---|
| Twist a finished outer wing by its tip | At least the stiffness used here, about 70 kN·m² |
| Hold the stick and push one aileron | At least 2,000 N·m per radian with both ailerons held |
| Shake the whole aircraft on the ground at every speed of swinging | The same swings as calculated. An engineer does this before the first flight |
| Shake each aileron tab by hand | Less than 0.7 mm of play at the back edge, before every flight |
| Pull on every balance weight | [24 times its weight sideways to the surface, 12 times along the hinge](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC23-629-1b.pdf), as the US guidance asks |
| Throw stones and ice at a piece of the new nose strip | No tear, no loose cloth |
| Start the engine cold on the small battery | Three starts at the lowest temperature you want to fly in |
| Turned-over mock-up | Both people out through either door |
| Flight tests | Speed goes up in small steps, never past the last step that was calm |

**Before every flight:** no free play in any control surface, and every weight tight. A loose hinge or a lost weight can bring the shaking back.

## Not in this study

Ice on the wing, control feel with worn cables, the effect of the engine on the stall, and whether the wing shakes in the stream of the propeller. The rest of the shaking has [its own page](vibration.md).

# Welds and bolts, calculated

Portage, 24 December 2026. **A first calculation, not a proof.** Every number is an *estimate* from `analysis/concept/joints.py`. An aircraft engineer has to redo it, and test corners have to be welded and broken, before anyone flies.

## In short

**Several joints of our first drawing were too weak.** Tubes had been calculated, joints had not. Now every bolt, every corner of the frame, the wheel arms, the ends of the wing struts and the engine mount have been worked out and drawn again in B3 and B3 Plus.

| Place in the first drawing | Load against what it can carry | Now |
|---|---|---|
| Corners of the steel frame, the worst one | 741 % | 100 % |
| Engine mount in a sideways slide | 255 % | 98 % |
| Wooden wing beam at its root bolts | 250 % | 83 % |
| Main tube of the wheel arm | about 200 % | 98 % |
| Wooden wing beam at the strut bolts | 195 % | 97 % |
| Upper bolt of the wheel damper | 146 % | 69 % |
| Ends of the wing struts | 127 % | 85 % |

100 % means: at 1.5 times the hardest load in use, plus 15 % for joints, it would just break. The 1.5 and the 15 % are the margins of the [old US rules for small aircraft](https://www.govinfo.gov/content/pkg/CFR-2011-title14-vol1/pdf/CFR-2011-title14-vol1-part23.pdf).

## What changed

- **Corners of the frame.** Where a thin-walled tube is pushed from the side, its wall can dent. 152 small curved plates of thin steel now sit around the most loaded corners. Together they weigh 5.0 kg. Bending and fitting them by hand is a lot of work.
- **Weld seams.** The largest one needs a leg of 5 mm. Half of them need less than 2 mm.
- **Engine mount.** The first drawing had eight tubes that hardly held the engine sideways: loads were 2.6 times too high. Now two of the tubes cross to the other side and are welded where they cross. With the thicker walls for harder landings this adds about 1.0 kg.
- **Wheel arms.** Thinner tubes, with a second shell around the outer end. The whole arm is hardened in an oven after welding. That makes it 1.8 kg lighter per aircraft, but it needs a heat-treatment shop and [welding rod that can be hardened too](https://issuu.com/vintageeaa/docs/2020_july-august_vintage_airplane_magazine/s/13227554). A repair means hardening again.
- **Wing struts.** Five bolts at each end of the front strut, three in the rear one, in steel ends. The wooden beams get aluminium bushes, so that bolts do not crush the wood.
- **Bolts.** Aircraft bolts from the usual [AN list](https://www.pegasusautoracing.com/2021/096.pdf): 11 mm at wing and struts, 13 and 16 mm at the wheel dampers, 16 mm in the wheel arms, 10 mm at the engine mount.

## Small fins on the wing

Vortex generators are rows of fins about 1 cm high near the front of the wing. They stir the air so that it follows the wing for longer at low speed. The aircraft can then fly a little slower before the wing stalls, and the ailerons keep working.

- **Others have measured a gain of a few knots.** See [AVweb](https://avweb.com/features/vortex-generators-50-years-of-performance-benefits/), [an owner's test on a Glasair Sportsman](https://glasair-owners.com/glastar-sportsman/mods-glastar-sportsman/vortex-generators-on-a-sportsman/) and [AOPA](https://www.aopa.org/news-and-media/all-news/2007/may/01/positive-force).
- **They cost about 0.4 kg** and can be glued on after the first flights, row by row, with tufts of wool to see what the air does.
- **The 99 of 100 depends on them.** Without them I get about 93 of 100. The effect on this wing is an estimate until it is measured.

## How it was done

- The loads come from the 46 load cases of the [steel frame](steel-frame.md).
- Plates with holes follow the [US Air Force stress manual](https://engineeringlibrary.org/reference/lug-analysis-air-force-stress-manual).
- Corners follow the formulas for welded steel tubes used in building. They are written down from memory and were made for thicker tubes, so this is **the least certain part**.
- Weld metal counts with 483 MPa. Hardened arms count with 750 MPa, 13 % less at the seams. Both are our own careful guesses.

## What it does not cover

- **Repeated load.** Welds crack after many small shakes, not after one big one. That has [its own study](fatigue.md), and longer, flatter seams are now drawn at 117 places.
- Bad welds, rust, and shrinking of the frame while it cools.
- Lasting bend of bolts. They are only checked against breaking.
- The strength of the exact plywood and glue you buy.

## Next steps

1. An engineer checks the corners and the wheel arms first.
2. Weld and break three test corners: damper mount, wheel arm, strut foot.
3. Pull a wooden test beam with its bushes until it breaks.

# Engine, propeller and parachute study (concept X1)

22 December 2026. For one private, non-commercial aircraft built from scratch: a two-seat amphibian with a pusher propeller, about 920 kg at take-off. It needs 105-120 kW for take-off and 45-65 kW in cruise.

**Marks.** C = Confirmed (maker or regulator). R = Reported (press, dealer, forum). U = Unverified (general knowledge, or our own estimate or sum). The letter links to the source. "Earlier" means a figure from previous project work, not re-checked.

**Limit.** Web pages could not be opened. Every linked figure, including those marked C, was read from a search summary of that page. Check the original before using a figure in a design decision.

## Recommendation

1. **Engine: Rotax 916 iS.** It gives close to the power needed at low mass, and burns road petrol with up to 10% ethanol. Its sister engine, the 915, has already flown in pusher amphibians.
2. **Second choice, kept open: UL Power 520i.** It gives more power on ordinary road petrol, without a turbo, radiator or gearbox, and is likely to cost much less. We found no pusher amphibian that uses it, so its cooling is unproven.
3. **Propeller: Airmaster AP431H pusher**, three blades, about 1.75 m, with reverse. Airmaster lists it for the 916, but the listed version feathers and does not reverse. Get reverse confirmed in writing before the design is frozen.
4. **Parachute: reserve space and 35 kg for the Galaxy GRS 6/990**, rated to 990 kg.
5. **Do not boost any engine.** If more thrust is needed, make the aircraft lighter or buy a stronger engine.

### Choose the engine by final mass

Each 100 kg saved cuts the power needed by about 12 kW (U, using the same power per kilogram as the present sizing). A lighter aircraft can use a cheaper engine.

| Final take-off mass | Power needed (U) | Rotax option | UL Power option |
|---|---|---|---|
| 650 kg | 74-85 kW | 914 (84.5 kW) | 350iS (92 kW) |
| 750 kg | 86-98 kW | 915 iS (105 kW) | 390iS (108 kW) |
| 850 kg | 97-111 kW | 915 iS, or 916 iS for margin | 520i (127 kW) |
| 920 kg | 105-120 kW | 916 iS (117 kW): 3 kW short of the top, no margin | 520i (127 kW) |

## 1. Engines a private builder can buy

### Power, torque and mass

A gearbox multiplies engine torque, so compare the torque at the propeller. Propeller torque and installed mass are our own figures (U) unless linked. Installed mass adds radiator, fluids, hoses, mount and battery. Where one power figure is shown, no separate continuous rating was found.

| Engine | Take-off / continuous power | Engine torque; torque at propeller | Full power held up to | Dry mass | Installed mass |
|---|---|---|---|---|---|
| Rotax 912 ULS | 73.5 kW [R][k22] / 69 kW (U) | 121 Nm at 5,800 rpm (U); 290 Nm | sea level | 62 kg [R][k22] | 80-90 kg |
| Rotax 912 iS | 73.5 / 72 kW [C][r912is] | 121 Nm at 5,800 rpm (U); 290 Nm | sea level | 63.6 kg [C][r912is] | 85-95 kg |
| Rotax 914 UL | 84.5 kW [C][r914ds] / 73.5 kW (U) | 139 Nm at 5,800 rpm (U); 340 Nm | not found | 70 kg [R][k22] | 90-100 kg |
| Edge EP915ECi (modified 912) | 89 kW [C][ep915] | 147 Nm at 5,800 rpm (U); 360 Nm | sea level | 57 kg, bare [R][k23] | 80-90 kg |
| Rotax 915 iS | 105 / 101 kW [R][r915w] | 173 Nm at 5,800 rpm (U); 440 Nm | 15,000 ft (U) | 84.6 kg [R][r915w] | 111 kg [R][k22]; plan 110-120 kg |
| **Rotax 916 iS** | 117 kW for 5 minutes / 101 kW [C][r916f] | 193 Nm at 5,800 rpm [C][r916f]; 490 Nm | 15,000 ft at continuous power; 23,000 ft on one variant [C][tcds] | 85.8 kg [C][tcds] | 110-120 kg |
| Edge EP917Ti (modified 915) | 118 or 133 kW [C][ep917] | 224 Nm at 5,800 rpm [C][ep917]; 570 Nm | not found | 81.5 kg [C][ep917] | 105-115 kg |
| UL Power 350iS | 92 kW at 2,800 rpm [C][ul350] | 320 Nm at 2,400 rpm [C][ul350]; 310 Nm | sea level | 78 kg, ready to fly [C][ul350] | 95-105 kg |
| UL Power 390iS | 108 kW at 2,800 rpm [C][ul390] | 370 Nm at 2,800 rpm [C][ul390]; same | sea level | 100 kg, ready to fly [C][ul390] | 115-125 kg |
| **UL Power 520i** | 127 kW at 2,800 rpm [C][ul520i] | 438 Nm at 2,400 rpm [C][ul520i]; 430 Nm | sea level | 108 kg, ready to fly [C][ul520i] | 125-135 kg |
| UL Power 520iS | 138 kW at 2,800 rpm [C][ul520is] | 465 Nm at 2,800 rpm [C][ul520is]; same | sea level | 108 kg, ready to fly [C][ul520is] | 125-135 kg |
| UL Power 520T | 164 kW at 2,700 rpm [C][ul520t] | 580 Nm at 2,700 rpm (U); same | 15,000 ft [C][ul520t] | 122 kg [C][ul520t] | 145-155 kg |
| Jabiru 3300 | 89 kW at 3,300 rpm [R][k23] | 259 Nm at 3,300 rpm (U); same | sea level | 81-84 kg [R][jab] [R][k23] | 95-105 kg |
| AeroMomentum AM15T | 119 kW [C][am15t] | 196 Nm at 5,800 rpm (U); 510 Nm | not found | 98 kg [C][am15t] | 120-130 kg |
| Viking 130 | 97 kW [R][vikw] | not found | not found | 83-102 kg [R][vikm] | not found |
| Titan X-340 | 124-134 kW [R][k21] | 440-475 Nm at 2,700 rpm (U); same | sea level | 111 kg [R][k21] | 140-150 kg |
| Lycoming O-320 / IO-320 | 119 kW [R][krotax] | 420 Nm at 2,700 rpm (U); same | sea level | 116 kg [R][k23] | 145-155 kg |
| Lycoming O-360 / IO-360, Superior XP-360 | 134 kW [R][k23] | 475 Nm at 2,700 rpm (U); same | sea level | 129-132 kg, Lycoming [R][k23] | 155-165 kg |
| Continental CD-135 / CD-155 | 99 kW (U) / 114 kW [C][cdspec] | CD-155: 470 Nm at the propeller | not found | 134 kg [C][cdspec] | 175-185 kg |
| Austro AE300 | 123.5 kW [C][ae] | 510 Nm at the propeller | 11,800 ft [C][aefaa] | 186 kg [C][ae] | 225-235 kg |
| DeltaHawk DHK180 | 134 kW [C][dh] | not found | not found | 162 kg with accessories [C][dh] | about 200 kg |
| Turbotech TP-R90 | 100 kW peak / 90 kW [R][tt]; 105 kW per AOPA [R][aopa] | not found | not found | 74 kg with electronics [R][tt] | 90-100 kg |

### Fuel, life and price

| Engine | Road petrol and ethanol | Fuel burn | Overhaul interval | New price, USD | Ignition and computer backup |
|---|---|---|---|---|---|
| 912 ULS | 10% ethanol [C][broch] | not found | 2,000 h [R][w912] or 15 years (U) | 23,700 [R][motive] to 27,200 [R][ctrl912] | Two ignition circuits, no computer (U) |
| 912 iS | RON 95 [C][r912is], 10% ethanol [C][broch] | not found | 2,000 h [C][r912is] or 15 years (U) | 30,100 [R][motive] to 34,200 [R][ctrlrotax] | Two computer lanes, two generators [R][fh] |
| 914 UL | RON 95 [C][r914ds], 10% ethanol [C][broch] | not found | 2,000 h [C][r914] or 15 years (U) | 33,700 in 2022 [R][k22] | Two ignition circuits (U) |
| Edge EP915ECi, EP917Ti | not found | not found | not found | EP915ECi: EUR 30,550 before tax [C][ep915]; EP917Ti not found | not found |
| 915 iS | 10% ethanol [C][broch] | 280-310 g/kWh (R, earlier) | 1,200 h, or 2,000 h for newer engines with conditions [R][kit2000]; calendar limit not found | 44,000 [R][k25] to 51,700 (R, earlier) | As 912 iS (U) |
| **916 iS** | RON 95, 10% ethanol [C][r916] | as 915 (U): 17-27 L/h at 45-65 kW | 2,000 h [C][r916]; calendar limit not found | 54,000 [R][k25] to 59,500 (R, earlier) | As 912 iS (U) |
| UL 350iS / 390iS / 520iS | RON 97, 20% ethanol [C][ulom] | 18 / 21 / 25 L/h in cruise [C][ulom] | 2,000 h or 12 years [C][ultbo] | 24,000 / 30,000 / 32,500 in 2022 [R][k22] | Two ignition circuits [C][ul520is]; second computer optional [C][ulred] |
| **UL 520i** | RON 91 on new engines [C][ul520i], 20% ethanol [C][ulom] | about 25 L/h in cruise [C][ul520i] | 2,000 h or 12 years [C][ultbo] | not found | As above |
| UL 520T | RON 97, 20% ethanol [C][ulom] | 33-41 L/h in cruise [C][ul520t] | 1,500 h or 12 years [C][ultbo] | not found | As above |
| Jabiru 3300 | not found | not found | top end about 1,000 h [R][k25] | 20,900 in 2023 [R][k23] | not found |
| AeroMomentum AM15T | not found | not found | 1,500 h [C][am15t] | 17,000 [C][am15t] | not found |
| Viking 130 | not found | not found | not found | not found | not found |
| Titan X-340 | not found | 260-300 g/kWh (U) | 2,000 or 2,400 h [R][k25] | 29,000 in 2021 [R][k21] | Two magnetos, no electricity needed (U) |
| Lycoming O-320, O-360 | Some take AKI 91 or 93, but **no ethanol** [C][lysi] | 260-300 g/kWh (U) | Up to 2,600 h on many new engines [C][lytbo]; 12 years (U) | about 40,000 in 2023 [R][k23] | As Titan |
| Superior XP-360 | Premium road petrol [C][supfaq]; ethanol not found | 260-300 g/kWh (U) | 2,000 h [C][supfaq] | 30,600-31,900, unassembled [R][supkit] | As Titan |
| CD-155 | Jet A-1, road diesel [C][cd155] | 18.5 L/h at best economy [C][cd155] | 2,100 h or 12 years, then replaced [C][cd155] | not found | Needs electricity (U) |
| AE300 | Jet A-1 [C][ae] | 19 L/h at 74 kW, 35 L/h at 123.5 kW [C][ae]; 205-227 g/kWh (U) | 1,800 h [C][ae] | not found | Needs electricity (U) |
| DHK180 | Jet A [R][dhcert] | 27.6 L/h at 101 kW [C][dh]; 219 g/kWh (U) | not found | about 60,000 target (R; page not traced) | Mechanical injection [R][dhcert] |
| TP-R90 | Jet A-1, diesel, avgas [R][tt] | not found | not found | not found | not found |

**Used engines.** Few reliable prices were found. Asking prices seen: USD 24,000 for an IO-360 with 721 hours (R, private advert, not linked) and USD 8,000 for an O-320 with pitted cylinders [R][barn]. No used 915 or 916 price was found. Avoid any engine without full logbooks, or one that has been under water (U).

### Ranking at 920 kg

| Rank | Engine | Maturity and service | Pusher use | Reason |
|---|---|---|---|---|
| 1 | Rotax 916 iS | Announced in 2023 [R][w912]; widest small-engine service network (U) | 915 flown in the SeaRey [R][kit915] and Vickers Wave [R][wave] | Best-supported light engine with enough power |
| 2 | UL Power 520i | Small maker (U); no failure statistics found | Reverse rotation is sold on the 520iS [C][ulrr], not confirmed for the 520i; no amphibian found | More power, simpler, any road petrol; cooling unproven |
| 3 | Rotax 915 iS | Older than the 916 (U) | As above | No margin at 920 kg; first choice if the aircraft gets lighter |
| 4 | Titan X-340, Lycoming, Superior | Most proven; parts almost everywhere (U) | Lake amphibians use an O-360 pusher [R][lake] | 30-45 kg heavier; Lycoming bars ethanol |
| 5 | Edge EP917Ti | Small Norwegian specialist [C][ep917] | As 915 (U) | Strong and light; no overhaul interval or price found |
| 6 | UL Power 520T | As 520i | As 520i | Unneeded power, higher fuel burn |
| 7 | AeroMomentum AM15T | Converted car engine (U); maker's figures only | None found | Very cheap, little evidence |
| 8 | CD-155, AE300, DHK180 | Certified diesels [C][cd155] [R][dhcert] | None found | 65-115 kg heavier |
| 9 | Turbotech TP-R90 | About 50 planned for 2025 [R][aopa] | None found | Power, price and life unclear |
| Out | 912 ULS, 912 iS, 914, EP915ECi, 350iS, CD-135, Jabiru, Viking | | | Too weak at 920 kg |
| Out | UL 390iS and 520iS | | | Need premium petrol; the 520i does the same job on ordinary petrol |
| Out | Lycoming IO-390 | | | About 157 kW (U): more power and mass than needed |

### What decides it

- **Power per installed kilogram (U).** The 916 and 520i are level, near 1 kW/kg. Lycoming types reach 0.8-0.9 and diesels 0.5-0.7. The engine sits high and behind the cabin, where extra mass hurts balance most.
- **Diesel does not pay here (U).** It saves about 4 kg of fuel per hour, but the CD-155 is about 65 kg heavier. Breaking even takes about 16 hours of non-stop cruise.
- **Ethanol** attracts water and attacks some resins (U). Tanks built into a composite hull need an ethanol-proof lining.
- **Propeller speed (U).** A 1.8 m propeller has a tip speed of Mach 0.63 on the 916 and 0.78 on the 520i at 2,800 rpm. At 3,300 rpm it reaches 0.91, which is loud and wastes power.
- **Altitude.** An engine without a turbo loses about a quarter of its power by 8,000 ft (U). That favours the 916 for mountain lakes.
- **Failure record.** In an Australian study of 2009-2014, about 1 in 35 aircraft were affected for Rotax, Lycoming and Continental alike. Jabiru had more than twice the hourly rate of any other maker [C][atsb]. The study predates the 915 and 916 (U).

### Safety notices on Rotax engines

| Date | Engines | Fault or action |
|---|---|---|
| Apr 2025 | Some 912 iS and 915 iS | Repeated checks of the battery backup that keeps the engine running [C][faabat] |
| Nov 2025 | All 915 and 916 | Gearbox collar nut missing on a new engine; the propeller could be lost [C][ad25] |
| Jun 2026 | 912 and 914 families | Gearbox inspection; exact fault not found [C][ad26g] |
| Sep 2026 | Some 915 and 916 | Turbo housing can crack and leak oil [C][ad26t]; fire risk if it reaches hot parts [R][avweb] |

Buy only an engine built after these fixes. The pilot cannot see a pusher engine, so fit a fire detector and a rear camera. The 916 stops if all electrical power is lost [R][ems], so give it an independent backup battery.

### What would change the ranking

- **Final mass below about 850 kg:** 915 iS. Below 650 kg: 914.
- **UL 520i passes a hot-day cooling test as a pusher:** it could take first place on cost and simplicity.
- **Only jet fuel or diesel is sold where it flies:** CD-155, in a larger aircraft.
- **More Rotax notices:** 520i or Titan X-340.

## 2. What amphibian builders choose, and what goes wrong

SeaRey builders most often choose the 100 hp Rotax 912, with the turbocharged 914 as the stronger option [R][srkit]. Heavier types such as the Lake use Lycomings [R][lake].

| Problem | What happened | What to do on X1 |
|---|---|---|
| Hot running | The SeaRey with a 915 needed a large radiator, a scoop and a fan [R][kit915]. Rotax owners say pushers run hotter [R][hot]. Seawind pilots saw cylinder heads at 199-232 °C and wanted a new cowling [R][seawind]. | Test slow taxiing and full power on a hot day before first flight. Measure every cylinder. |
| Parts hitting the propeller | A SeaRey exhaust muffler came loose, struck the propeller and stopped the engine [R][srmuff]. | Two separate fixings on every part ahead of the propeller. No loose items in the cabin. |
| Fuel starvation | A blocked fuel strainer contributed to a 2023 SeaRey forced landing [C][ntsb]. Low fuel flow was blamed for a 2005 accident [C][tsb]. | Filters that can be reached, and a measured flow test. |
| Corrosion | Icon tells A5 owners to rinse after every salt-water flight [C][icon], and warns that its metal fittings are not corrosion-proof. | Fresh-water rinse points for radiator, cooler and engine bay. |
| Flooded engine | Rotax requires a submerged engine to be labelled as such [C][rsub]. Starting it to dry it can add damage [R][rwet]. | Do not restart; have it stripped. |

No engine maker's limit for salt-water use was found.

## 3. Propeller

Reverse (or beta) turns the blades to push air forward. It slows the aircraft on water, ice and snow, and lets it back away from a dock.

| Propeller | Engine | Pusher | Reverse | Mass | Price |
|---|---|---|---|---|---|
| **Airmaster AP431H**, 3 blades, 1.73-1.78 m | 915 and 916 [C][am431] | Yes [C][am431] | **Not confirmed**; listed version feathers | 11.5 kg for a related AP431 [C][ambro] | not found |
| Airmaster AP342, 4 blades, 1.73 m | 915; 916 not listed [C][am342] | Yes [C][am342] | Yes, optional [C][am342] | not found | not found |
| Airmaster AP332, 3 blades, 1.65-1.78 m | Rotax, 100-150 hp [R][am332] | Yes [R][am332] | Option shown on a tractor version [C][amrev] | not found | not found |
| MT-Propeller MTV-34, 1.50-1.78 m | Up to 141 hp when certified in 2018, so 915 but not 916 [C][mtp] | Flown on SeaRey [R][mtsr] and Vickers Wave [R][wave] | not found | 9.5 kg [C][mtc] plus 1 kg governor [C][mtp] | not found |
| DUC 01-35-002, 3 blades | 100-150 hp [R][duc] | Yes [R][duc] | not found | 6.8 kg without pitch control [R][duc] | not found |
| E-Props Glorieuse, 3 blades | 915 and 916 [C][ep] | In development [C][ep] | not found | about 4 kg complete [C][ep] | not found |
| Helix, Woodcomp, Kaspar | nothing found | | | | |

- **Reverse or feather, not both,** on one Airmaster hub [C][ambro]. Feathering stretches the glide after an engine failure; reverse helps on every water landing. We suggest reverse.
- **In-flight protection.** Airmaster describes software and mechanical locks that block reverse above a set rpm [C][amrev]. Add a sensor that allows it only on water or ground.
- **Water erosion.** Ask for metal leading edges. E-Props bonds replaceable titanium edges to some blades over 1.7 m [C][eti]. Nothing was found for Airmaster's blades.
- **Buy, do not make (U).** The curved blades on military transports suit far higher speed and power. A failed home-made blade can tear the engine off.
- **If Airmaster says no to reverse:** use the 915 with the AP342, or the 916 with a small electric docking thruster.

## 4. Nitrous, extra boost or a changed engine computer

- **Warranty.** For the 912 and 914, Rotax says the effects of unapproved changes cannot be predicted and its warranty does not cover the damage [C][rmod]. Its 914 manual also excludes liability [C][rim]. No Rotax text naming nitrous or reprogramming was found.
- **Damage.** A wrong nitrous mixture causes detonation, which can destroy an engine [R][nitro]. The 916 is already turbocharged, and its full power is limited to five minutes [C][r916f]. Extra torque also strains the gearbox and propeller, and a failure at take-off leaves the least time to react (U).
- **Better route.** Edge sells ready-modified Rotax-based engines [C][ep917]. Its warranty terms and overhaul interval were not found.

## 5. Whole-aircraft parachute

| System | Rated mass | Top speed for use | System mass | Repack | Price, USD |
|---|---|---|---|---|---|
| **Galaxy GRS 6/990** | 990 kg [C][gal] | 320 km/h [C][gal] | 28.9 kg plus 1.1 kg sling [C][gal] | 6 years; 30-year life [C][gal] | not found |
| Stratos Magnum 901 | 950 kg [C][mag] | 320 km/h [C][mag] | 17.6 kg [C][mag]; about 26 kg with cables [R][sling] | 6 years [C][mag] | 12,000 [R][ufly] to 13,500 [R][slingp] |
| BRS-6 1800 | 816 kg, **too small** [R][brs] | 282 km/h, from a garbled copy [R][brs] | 16.8 kg [R][brs] | 6 years [R][brs] | 18,160 for the RV-7/9 kit [R][rv7] |
| BRS for the Van's RV-10 | about 1,225 kg (U) | not found | 37 kg [R][rv10w] | not found | 25,990 [R][rv10] |
| Junkers | nothing found for this mass | | | | |

- **Why the Galaxy.** Aircraft usually gain mass during a build (U). The Magnum allows 3% growth and the Galaxy almost 8%. If the final mass is safely under 950 kg, the Magnum saves about 11 kg.
- **Rocket replacement interval:** not found. One older dealer page gives nine years for a Galaxy repack, new rocket included [R][galold].
- **Pusher problem.** The rocket and straps must clear the pylon and propeller, and the engine must be stopped first (U). Fix the rocket's position before drawing the cabin roof.

## 6. Corrections and questions

**Changes to earlier facts.** The 915 iS interval is no longer simply 1,200 hours. Newer engines can reach 2,000 if run from new on a specified oil and a lower oil-temperature limit [R][kit2000]. Lower prices were also seen for the 912 iS, 915 iS and 916 iS.

**Ask in writing:**

- **Airmaster and MT-Propeller:** reversing pusher propellers for the 916 and UL 520i, with price, mass and metal leading edges.
- **UL Power:** price, pusher cooling, salt water, and the reverse-rotation 520i.
- **Rotax dealer:** fixed serial numbers, pusher cooling and salt water. The "iS" meets an ASTM standard and the "iSc" is certified [C][r916ds]; a homebuilt normally needs only the "iS" (U).
- **Galaxy and Stratos:** price, rocket life and pusher experience.

[ad25]: https://ad.easa.europa.eu/blob/EASA_AD_2025_0267_E.pdf/EAD_2025-0267-E_1
[ad26g]: https://www.caa.co.uk/data-and-publications/publications/documents/content/easa-ead-2026-0121-e/
[ad26t]: https://www.transportation.gov/regulations/federal-register-documents/2026-22307
[ae]: https://www.diamondaircraft.com/fileadmin/diamondaircraft/products/austro-engine/AE_E4_Series_Factsheet_screen.pdf
[aefaa]: https://www.diamondaircraft.com/en/about-diamond/newsroom/news/article/diamond-aircraft-receives-faa-certification-for-austro-engine-ae300-powerplant/
[am15t]: https://aeromomentum.com/am15t-160hp/
[am332]: https://www.aeroexpo.online/prod/airmaster-propellers/product-176428-42489.html
[am342]: https://www.propellor.com/ap342apf-wwl68z
[am431]: https://www.propellor.com/rotax-916
[ambro]: https://www.propellor.com/Content/Images/uploaded/Documents/Brochures/AP433-431%20Brochure.pdf
[amrev]: https://www.propellor.com/reversing-option
[aopa]: https://aopa.org/news-and-media/all-news/2025/april/pilot/french-revolution
[atsb]: https://www.atsb.gov.au/node/2286
[avweb]: https://avweb.com/aviation-news/rotax-orders-turbo-service-before-flight/
[barn]: https://barnstormers.com/category-18237-Engines---Piston--Avco-Lycoming.html
[broch]: https://www.rotax-owner.com/pdf/brochure-all.pdf
[brs]: https://www.scribd.com/document/554118029/020002-01-Rev-A
[cd155]: https://continental.aero/cd-155/
[cdspec]: https://continental.aero/wp-content/uploads/2026/03/Continental-specsheet-JetA-CD155-Engine-Series-v5_WEB.pdf
[ctrl912]: https://www.controller.com/listings/for-sale/rotax/912-uls/engines/30120
[ctrlrotax]: https://www.controller.com/listings/for-sale/rotax/engines/30120
[dh]: https://www.deltahawk.com/wp-content/uploads/2023/09/DHE23008-Specification-Sheet.GA-Market.V2.07.11.23.pdf
[dhcert]: https://avweb.com/aviation-news/deltahawk-dhk180-receives-faa-certification
[duc]: https://aeroexpo.online/prod/duc-helices-propellers/product-171307-41498.html
[ems]: https://rotax-owner.com/en/912is-technical-questions/7870-912is-915is-ems-power?start=0
[ep]: https://aircraft.e-props.fr/glorieuse.php
[ep915]: https://shop.edgeperformance.no/produkt/aviation-engines/ep-boxer-motorer/ep915eci-120hp
[ep917]: https://shop.edgeperformance.no/produkt/aviation-engines/ep-boxer-motorer/ep917ti-180hp-turbo-efi-fadec
[eti]: https://aviation.e-props.fr/docs/Eprops-Titanium-protection-EN.pdf
[faabat]: https://www.govinfo.gov/content/pkg/FR-2025-04-04/html/2025-05852.htm
[fh]: https://fahrzeugtechnik.fh-joanneum.at/veranstaltungen/2012-2013/2013-02-27-Rotax-912iS.pdf
[gal]: https://www.galaxysky.cz/grs-6-990-1190-sds-ff-245m2-p44-en
[galold]: https://sportair.aero/?p=1050
[hot]: https://www.rotax-owner.com/en/915is-technical-questions/8874-coolant
[icon]: https://www.iconaircraft.com/2020/10/23/how-to-rinse-the-a5-after-salt-water-operations/
[jab]: https://www.wikipedia.org/wiki/Jabiru_3300
[k21]: https://www.kitplanes.com/2021-engine-buyers-guide-flat-four-stroke-gasoline/
[k22]: https://www.kitplanes.com/flat-four-stroke-gasoline-2022-engines-buyers-guide/
[k23]: https://www.kitplanes.com/flat-four-stroke-gasoline-engine-buyers-guide-2023/
[k25]: https://www.kitplanes.com/2025-engine-buyers-guide/
[kit2000]: https://www.kitplanes.com/rotax-915-is-2000-hour-tbo/
[kit915]: https://www.kitplanes.com/rotaxs-915-is-is-ready-to-roll/
[krotax]: https://www.kitplanes.com/rotax-anyone/
[lake]: https://en.wikipedia.org/wiki/Lake_Buccaneer
[lysi]: https://www.easa.europa.eu/community/system/files/2022-10/SI1070AB%20Specified%20Fuels.pdf
[lytbo]: https://www.lycoming.com/press/lycoming-engines-introduces-extended-2600-hour-tbo
[mag]: https://www.stratos07.cz/en/experimental-category/weight-801---978-kg/5cee48532c39f-magnum-901
[motive]: https://motive.aero/products
[mtc]: https://www.easa.europa.eu/en/document-library/type-certificates/propeller-cs-p/easap049-mt-propeller-entwicklung-gmbh-mtv-34
[mtp]: https://www.aviationpros.com/engines-components/aircraft-engines/propellers-rotors-blades/press-release/12439277/mtpropeller-mtv34-certified-for-engines-up-to-141-shp-with-a-system-weight-of-approx-10-kg-22-lbs
[mtsr]: https://planeandpilotmag.com/the-changing-face-of-light-sport-aircraft-speed-and-safety-behind-single-lever-control/
[nitro]: https://en.wikipedia.org/wiki/Nitrous_oxide_engine
[ntsb]: https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/192333/pdf
[r912is]: https://www.flyrotax.com/products/912-is-sport-isc-sport
[r914]: https://www.flyrotax.com/products/914-ul-f
[r914ds]: https://www.flyrotax.com/assets/files/products/DatasheetAircraft-Engine-Rotax-914UL-F.pdf
[r915w]: https://wikipedia.com/wiki/Rotax_915iS
[r916]: https://www.flyrotax.com/products/916-is-c
[r916ds]: https://www.flyrotax.com/assets/filesDistributors/dis0004/Dataheet_916_A4_cropmarks.pdf
[r916f]: https://www.flyrotax.com/assets/files/products/Rotax-916iSc-Product_Folder.pdf
[rim]: https://www.manualslib.com/manual/1533101/Rotax-914-F.html?page=11
[rmod]: https://aquila-aviation.de/wp-content/uploads/2019/08/SI_912_020R11_SI_914_022R11_Rotax_modifications.pdf
[rsub]: https://www.manualslib.com/manual/1344179/Rotax-912-Isc.html?page=75
[rv10]: https://www.kitplanes.com/brs-whole-aircraft-parachute-for-vans-rv-10/
[rv10w]: https://avweb.com/flight-safety/brs-releases-parachute-for-vans-rv-10/
[rv7]: https://www.aircraftspruce.com/catalog/pnpages/13-20967.php
[rwet]: https://www.aircraftspruce.com/cps/pdf/Part57.pdf
[seawind]: https://www.seawindpilots.com/archives/old-newsletter-archive/1996
[sling]: https://slingpilots.com/forum/viewtopic.php?p=297
[slingp]: https://www.slingpilots.com/forum/viewtopic.php?p=2047
[srkit]: https://www.kitplanes.com/searey-lsx-amphibian/
[srmuff]: https://generalaviationnews.com/2026/06/12/searey-crash-muffler-separation/
[supfaq]: https://superiorairparts.com/xp-series-engine/faq/
[supkit]: https://www.aircraftspruce.com/catalog/eppages/superiorxp.php
[tcds]: https://www.easa.europa.eu/sites/default/files/dfu/TCDS_E_121_Issue17_181223.pdf
[tsb]: https://tsb.gc.ca/sites/default/files/rapports-reports/aviation/A05O0125/eng/A05O0125.pdf
[tt]: https://aeroexpo.online/prod/turbotech/product-187984-77953.html
[ufly]: https://uflyit.com/Magnum%20Parachutes%202.htm
[ul350]: https://ulpower.com/en/engines/ul350/ul350is
[ul390]: https://ulpower.com/en/engines/ul390/ul390is
[ul520i]: https://ulpower.com/en/engines/ul520/ul520i
[ul520is]: https://ulpower.com/en/engines/ul520/ul520is
[ul520t]: https://ulpower.com/en/engines/ul520/ul520t
[ulom]: https://ulpower.com/content/1-engines/5-manuals/om-ul260-520t-revision-10.pdf
[ulred]: https://ulpower.com/en/engines/faq/redundant-components
[ulrr]: https://ulpower.com/en/engines/ul520/ul520isrr
[ultbo]: https://ulpower.com/en/engines/faq/ulpower-engine-tbo
[vikm]: https://aeromomentum.com/?p=208
[vikw]: https://www.wikipedia.org/wiki/Viking_110
[w912]: https://en.wikipedia.org/wiki/Rotax_912
[wave]: https://planeandpilotmag.com/vickers-wave-first-flight-accomplished-successfully/

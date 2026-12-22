"""Real aircraft used to test the model. Field and climb numbers are predictions; f0 is
back-calculated from published cruise data, so cruise itself is not an independent check.

Published figures come from handbooks, manufacturer sheets and flight tests quoted in the trade
press (see docs/references.md). Sources disagree by 5-15 % for several of these aircraft.
"""
from .core import Aircraft, Engine, Hull, Propeller, FT

# Power, mass, life and price: docs/research/propulsion-and-components.md. Installed mass is the top of the
# range found there (radiators, fluids, exhaust, mount and battery included).
R912IS = Engine("Rotax 912 iS", 73.5, 72.0, 0.262, 95, 0, 0.745, 2000, 34000)
R914 = Engine("Rotax 914 UL", 84.5, 73.5, 0.285, 100, 4500, 0.745, 2000, 38000)
R915IS = Engine("Rotax 915 iS", 105.0, 101.0, 0.280, 120, 4570, 0.745, 2000, 50000)
R916IS = Engine("Rotax 916 iS", 117.0, 101.0, 0.270, 120, 4570, 0.745, 2000, 59500)
UL520I = Engine("UL Power 520i", 127.0, 115.0, 0.280, 135, 0, 0.745, 2000, 35000)
CD155 = Engine("Continental CD-155 (diesel)", 114.0, 107.0, 0.215, 185, 2400, 0.80, 2100, 75000)
IO360_180 = Engine("Lycoming O/IO-360 180 hp", 134.0, 134.0, 0.275, 165, 0, 0.72, 2000, 60000)
AM15T = Engine("AeroMomentum AM15T (car engine)", 119.0, 100.0, 0.290, 130, 2400, 0.745, 1500, 17000)  # maker's power, own estimates for the rest

ENGINE_CHOICE = (R912IS, R914, R915IS, R916IS, UL520I, IO360_180, CD155)

C172S = Aircraft("Cessna 172S (land)", 1157, 16.17, 11.0, 0.52, IO360_180, Propeller(1.93, False, 0.97),
                 1.54, 1.65, 1.95, 0.76, 0.02, 0.055, 0.0, 0.0, 4.5)
IO540_230 = Engine("Lycoming IO-540 230 hp", 171.5, 171.5, 0.275, 220, 0, 0.72, 2000, 80000)
C182T = Aircraft("Cessna 182T (land)", 1406, 16.2, 11.0, 0.43, IO540_230, Propeller(2.0, True, 0.97),
                 1.62, 1.80, 2.15, 0.77, 0.03, 0.06, 0.0, 0.0, 4.6)
A5 = Aircraft("ICON A5", 685, 12.54, 10.61, 0.53, R912IS, Propeller(1.73, False, 0.92),
              1.64, 1.85, 2.17, 0.80, 0.02, 0.055, 0.06, 0.65, 4.0, Hull(1.10, 20))
SEAREY = Aircraft("SeaRey Elite", 649, 14.6, 9.40, 0.72, R914, Propeller(1.73, False, 0.95),
                  1.60, 1.85, 2.10, 0.76, 0.02, 0.055, 0.05, 0.95, 4.0, Hull(1.12, 18))
LAKE = Aircraft("Lake LA-4 (180 hp)", 1089, 15.8, 11.58, 0.67, IO360_180, Propeller(1.83, True, 0.92),
                1.50, 1.75, 2.00, 0.78, 0.02, 0.055, 0.08, 1.05, 4.6, Hull(1.15, 20))

# (metric, published low, published high) - runs in metres, climb in m/s
PUBLISHED = {
    C172S: dict(land_run=(293, 293), land_obstacle=(497, 497), climb=(3.7, 3.7)),
    C182T: dict(land_run=(242, 242), land_obstacle=(461, 461), climb=(4.7, 4.7)),
    A5: dict(land_run=(640 * FT, 710 * FT), water_run=(840 * FT, 920 * FT)),
    SEAREY: dict(water_run=(350 * FT, 400 * FT), climb=(4.1, 5.6)),
    LAKE: dict(land_run=(650 * FT, 650 * FT), water_run=(1125 * FT, 1125 * FT)),
}

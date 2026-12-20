# Calculations

Supplied by Ayman on 2026-12-20. The section "As given" is kept word for
word; "How the panel applies them" records the assumptions he set for the
mod.

## As given

Calculations used:

Spotting Range Stationary (m):
SpotRange=(ViewRange)-((CamoV/100)+CamoF*CVSFactor)*(ViewRange-50)

Spotting Range Moving (m):
requires camo values for moving vehicle
SpotRange=(ViewRange)-((CamoV/100)*CVSFactorMoving+CamoF*CVSFactor)*(ViewRange-50)

after firing (in bush):
When testing spotting ranges after firing, it seems like every gun has its own ratio of camo loss that is applied to vehicle camo and bush camo when firing, which is the same ratio the game displays for your vehicle camo / after firing (e.g. a tank with 10/1 camo loses 90% camo after firing and retains 10%).
When shooting only one bush can add camo, so the 50% and 80% are the same as there is no way to get 80% bush camo.
SpotRange=ViewRange – (CamoV / 100) + CamoF * CVSFactor) * CamoRetention * (ViewRange-50)

Unspotted Kill Range (m):
To kill a target unspotted your shell needs to reach it faster than its Spotting Rate. Seems to be vary between 1/7-1/5 of a second depending on range and shell velocity. Exact calculation unknown. The calculation assume 1/6 then subtracts 5m for safety.
UnspottedKillRange=ShellVelocity/6-5

Variables:
CamoV=Camo of Vehicle in %
CamoF=Combined Camo of Foilage
CVSFactor=Reduction factor of CVS, is 1/0.85/0.8 for No CVS/CVS/CVS in spotting slot
CVSFactorMoving=Reduction factor of CVS for moving tanks, is 1/0,9/0.875 for No CVS/CVS/CVS in spotting slot
CamoRetention= Factor of total camo a tank keeps after firing. Calculated as (Camo after firing / CamoV)

## How the panel applies them

- The spotting ranges are the distance at which an enemy spots YOUR tank.
  CamoV is your tank's current camo (stationary or moving), from the
  garage stats.
- Assume the enemy has CVS at 20%, i.e. CVS in the spotting slot:
  CVSFactor = 0.8, CVSFactorMoving = 0.875.
- ViewRange = your tank's current view range, but at least 470 m. The 470 m
  minimum is a setting in the garage's mod settings screen.
- Shown on the panel: Spotting Range Stationary, Spotting Range Moving
  (each as open ground / 25% / 50% / 80% bush, CamoF = 0, 0.25, 0.5 and 0.8),
  Unspotted Kill Range.
- Every spotting range is kept between 50 m and 445 m, as in the source
  spreadsheet (iyouxin's Spotting Calculator V5): `IF(x>445,445,IF(x>50,x,50))`.
- The after-firing formula is kept here but not shown on the panel yet.

Checked against the spreadsheet (sheet "Spotting (short)", CVS 20% column):
with camo 33.21 / 26.38 and view range 470 both give standing
331 / 247 / 163 / 62 and moving 373 / 289 / 205 / 104 (80/50/25% bush and open
in the sheet's order reversed). The panel and the sheet differ only when
they use different view ranges: the panel uses your own view range (508 m on
the Leopard 1), the sheet whatever is typed into it.

### Unspotted Kill Range (Ayman, 2026-12-20)

The panel uses the formula as given: `ShellVelocity / 6 - 5`. The 6 and the
5 are fixed and the same for every tank (a brief switch to a formula using
the tank's length was reverted the same day).

- ShellVelocity is the shell's real speed in m/s, as the garage shows it
  (stored speed / projectileSpeedFactor), from the tank's current setup.
- In battle it uses the shell currently loaded; in the garage it shows one
  value per shell, in the gun's shell order.
- Leopard 1, 105 mm L7A3 (speeds from the game's `germany/components/guns.xml`):
  DM13 APCR 1480 m/s -> 242 m, DM23 APCR 1613 m/s -> 264 m,
  DM11 HE 1173 m/s -> 191 m (190.5, rounded up by the game's Python 2).

### Leopard 1 dimensions, read from the game files (2026-12-20)

Not used by any formula; recorded for a later length row. Read from the
bounding boxes in the lod0 `.visual_processed` files and the component
positions in `item_defs/vehicles/germany/G89_Leopard1.xml` (turret facing
forward, gun level). The client's own collision models are `.havok` files
that were not decoded, so the mod's in-game reading may differ slightly.

| Part | Length (front-back) | Width | Notes |
|---|---|---|---|
| Chassis (tracks) | 6.40 m (z -3.08 to 3.32) | 3.24 m | |
| Hull | 6.95 m (z -3.63 to 3.33) | 3.31 m | sits 0.99 m above chassis origin |
| Turret | 3.79 m (z -1.96 to 1.83 on the tank) | 2.71 m | fully over the hull |
| Gun barrel | 4.44 m | | muzzle 2.59 m past the hull front |
| **Tank, without gun** | **6.95 m** | **3.31 m** | the hull is the longest part |
| **Tank, with gun forward** | **9.55 m** | | hull rear to muzzle |

Positions: hullPosition 0 0.99 0 (chassis), turret 0 0.503 0.541 (hull),
gunPosition 0 0.4 1.196 (turret). Muzzle z = 0.541 + 1.196 + 4.185 = 5.92.
Real-world Leopard 1: hull 7.09 m, 9.54 m with gun, so the game model is
true to scale. Height from these boxes is not reliable: the turret's box
reaches 4.3 m above the ground, which must include antennas.

Note on the after-firing formula: as written it has one more closing
bracket than opening ones. The reading consistent with the two formulas
above is:

    SpotRange = ViewRange - ((CamoV/100) + CamoF*CVSFactor) * CamoRetention * (ViewRange - 50)

Worked example (Leopard 1 from the garage screenshot, open ground, CamoF = 0,
view range 508 m so no minimum applies):

- stationary: 508 - (0.3321) * 458 = 355.9 m
- moving:     508 - (0.2638 * 0.875) * 458 = 402.3 m

# wot-camo-mod: WoT Camo Panel (wot-camo-panel)

A World of Tanks (PC, EU client) mod: a small panel for the tank you drive,
for its CURRENT setup (crew, skills, equipment, directives, consumables,
camo paint): camo stationary and moving, view range, the range an enemy
spots you at (stationary and moving, open ground / 25% / 50% / 80% bush) and the
unspotted kill range. Formulas: `docs/calculations.md`. Shown in the garage
and in battle, styled like the marks-of-excellence box. Ctrl + drag moves it;
garage and battle positions are saved separately. Settings, in the garage's mod
settings screen: the minimum enemy view range (470 m), which spotting rows
to show (open, 25%, 50%, 80% bush) and whether to show the current vehicle
values; all shown by default. Game folder:
`C:\Games\World_of_Tanks_EU` (client 2.4.2.2 when this was written).

## Build and install

    tools\python27\python.exe build.py            # dist\wot-camo-panel_<version>.wotmod
    tools\python27\python.exe build.py --install  # also copies it into the game's mods\<game version>\

Restart the game after installing. There is no hot reload.

## Design preview (before every game restart)

    powershell -File preview\render.ps1

This renders the real panel HTML/CSS with sample data where the mod places it,
over a 1080p battle screenshot, in the game's own fonts. Output goes to
`preview\out\` (`full.png`, `zoom.png`, `closeup.png`). The fonts are copied
from the game's `res\packages\gui-part2.pkg` into `preview\fonts\`. They are
Wargaming's files, so that folder is git-ignored and never committed.

## Values

- Garage: live from the game's own stats code, `VehicleParams(vehicle)`:
  `invisibilityStillFactor.current`, `invisibilityMovingFactor.current` (the
  first number of the garage's "33.21 / 6.94") and `circularVisionRadius`.
  Recomputed on `g_currentVehicle.onChanged`, so it follows equipment changes.
- Battle: the battle client has no crew or equipment data, so the mod saves
  camo and view range per tank in
  `mods\configs\wot-camo-panel\camo_cache.json` (also when you leave for
  battle) and reads them there. No base-value fallback: a missing tank shows
  "-".
- Spotting ranges and unspotted kill range: `src/res/scripts/client/wot_camo_panel/calc.py`
  (pure functions, tested in `tests/test_calc.py`), using the formulas in
  `docs/calculations.md`.
- Unspotted kill range: ShellVelocity / 6 - 5, the same 6 and 5 for every
  tank. Shell velocity: stored speed / `projectileSpeedFactor`. In battle
  the kill range uses the loaded shell (`ammo.getCurrentShellCD()`, updated
  on `onCurrentShellChanged`); in the garage, every shell.

## Tests

    python -m unittest discover -s tests
    tools\python27\python.exe -m unittest discover -s tests

## Placement

Defaults, measured on 1080p screenshots: battle, bottom right next to the
minimap; garage, under the MoE box beside the tank name. Ctrl + drag saves
the position to `mods\configs\wot-camo-panel\positions.json`: battle as
fractions of the free screen space, garage as px with the screen size they
were saved at. The garage panel shows only on the plain garage screen, and
hides while the tank setup is open.

Known limit (battle only): the battle panel window is a 256 x 256 surface.
While the cursor is visible (Ctrl in battle), that square can catch clicks
even where the panel is transparent, so keep it off the minimap.

## Layout

| Path | What it is |
|---|---|
| `src/meta.xml` | mod id (`wot-camo-panel`) and version |
| `src/res/scripts/client/gui/mods/mod_wot_camo_panel.py` | Python: reads the tank, injects the garage panel, opens the battle window, pushes data |
| `src/res/gui/gen_resources/wot-camo-panel.json` | registers the view `R.mods.wot_camo_panel.views.CamoPanelView` |
| `src/res/gui/gameface/mods/wot-camo-panel/camoPanel/` | the panel UI: `render.js` (markup, fills the panel), `camoPanel.css` (look, scoped under `.wcp`), `camoGarage.js`/`.css` (garage widget), `camoPanel.html`/`.js` (battle view) |
| `build.py` | compiles and packs the .wotmod |

## How it works

The same split as drizzer14's moe-calculator:

- **Garage:** the panel is injected into the garage page itself with
  OpenWG's `openwg_gameface.gf_mod_inject`. The mod patches `_onLoading` of
  a garage sub-view presenter (`VehicleMenuPresenter`, else
  `VehicleInventoryPresenter`; never one that already carries a mod, and not
  the ones the MoE Calculator or Garage Progress Bar use). On every mount it
  adds its view model (`wotCamoPanel`: a `data` JSON string, a `rev` push
  counter, a `setPosition` command) and loads `camoGarage.js` / `.css`. The
  panel lives and dies with the garage page: no window, no timer.
- Garage refreshes come from events, re-armed on every mount (leaving a
  battle rebuilds the garage and drops them): `g_currentVehicle.onChanged`,
  `ILoadoutController.onInteractorUpdated` (tank setup open or closed) and
  the lobby state machine's `onVisibleRouteChanged`. The JS also checks
  `rev` every 250 ms, because an idle garage page can hold back the "data
  changed" event.
- **Battle:** the battle HUD has no page to inject into, so the mod
  registers its own Gameface view and opens it as a small window on
  `WindowLayer.WINDOW` without focus, from `g_playerEvents.onAvatarReady`
  to `onAvatarBecomeNonPlayer`. Ctrl + left mouse down calls the view model
  command `dragStart`; Python then moves the window to the cursor every
  frame (`GUI.mcursor()`, converted to logical pixels with the interface
  scale) until `Keys.KEY_LEFTMOUSE` is released, then saves the position.

## Sources

- Decompiled client source: https://github.com/IzeBerg/wot-src (branch `EU`)
- Battle window and garage injection patterns:
  https://github.com/drizzer14/moe-calculator (`bridge/battle_view.py`,
  `bridge/gameface_bridge.py`, `gui/mods/mod_moe_calculator.py`,
  `.claude/skills/moe-battle/SKILL.md`, `.claude/skills/moe-garage/SKILL.md`)
- Garage stats code: `gui/shared/items_parameters/params.py` (`VehicleParams`)
  and `functions.py` (`getVehicleFactors`) in the client source above

## Fair play

Only show information about your own tank. Information about enemies
(reload timers, positions) is on Wargaming's list of banned mods.

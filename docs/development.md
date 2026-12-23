# WoT Camo Panel: for developers

How to build, test and change the mod. The player guide is the
[README](../README.md).

## How the numbers are calculated

From the Spotting Calculator V5 spreadsheet (see Credits in the README), with the enemy
using CVS in the spotting slot:

    Standing:  ViewRange - (CamoStanding/100 + Bush * 0.8) * (ViewRange - 50)
    Moving:    ViewRange - (CamoMoving/100 * 0.875 + Bush * 0.8) * (ViewRange - 50)
    each kept between 50 m and 445 m
    Unspotted kill:  ShellSpeed / 6 - 5

"Spotted at" is how close an enemy can come before they spot you; the unspotted kill range is
the closest an enemy can be when you kill it and still stay hidden.

Bush is 0, 0.25, 0.5 or 0.8. The full notes, with a worked example and the
check against the spreadsheet, are in [calculations.md](calculations.md).

## Build it yourself

Windows, with the game installed.

1. **Python 2.7.** The game runs Python 2.7 and loads compiled `.pyc`
   files, so the build must run under Python 2.7 too. The build expects it
   in `tools\python27\` (git-ignored). Download the official
   `python-2.7.18.amd64.msi` from
   https://www.python.org/downloads/release/python-2718/ and unpack it there
   without installing it, from the repo folder:

       msiexec /a python-2.7.18.amd64.msi /qb TARGETDIR=%CD%\tools\python27

2. **Game folder.** The build installs into `C:\Games\World_of_Tanks_EU`.
   For another folder, set it first: `set WOT_GAME=D:\Games\World_of_Tanks`
   (PowerShell: `$env:WOT_GAME = "D:\Games\World_of_Tanks"`).
3. **Build and install.** Close the game first: it locks installed mods.

       tools\python27\python.exe build.py            # dist\wot-camo-panel_<version>.wotmod
       tools\python27\python.exe build.py --install  # also copies it into the game's mods\<game version>\

   `--install` removes older copies of this mod and reads the game version
   from the game's `version.xml`. There is no hot reload: every change
   needs a game restart.
4. **Check it loaded.** The game's `game.log` gets a line
   `[wot-camo-panel] ('loaded',)` and, in the garage,
   `garage panel injected into the vehicle inventory` (or `vehicle menu`). Errors from the mod
   appear there too.

**Tests** (the formulas), under Python 3 and 2.7:

    python -m unittest discover -s tests
    tools\python27\python.exe -m unittest discover -s tests

**Design preview,** before restarting the game to see a design change:

    powershell -File preview\render.ps1

This renders the real panel HTML/CSS with sample data where the mod places
it, over screenshots from the game folder, in the game's own fonts (copied
from the game's `res\packages\gui-part2.pkg` into `preview\fonts\`, which is
git-ignored). Output goes to `preview\out\`.

**Making a release:** raise `<version>` in `src/meta.xml`, then build with
`--package`. Besides the `.wotmod` this makes `dist\wot-camo-panel_<version>.zip`,
the download for players: the mod plus OpenWG GameFace 1.2.2 (MIT, in
`third_party/openwg-gameface/`, as WGMods requires), laid out as
`mods\<game version>\`. Mod Menu is not bundled (0.1.3 did): a bundled copy
would load next to a newer one from a modpack. Always build with `--package`, so the ZIP and the
.wotmod hold the same build. Then

    gh release create v<version> dist\wot-camo-panel_<version>.zip dist\wot-camo-panel_<version>.wotmod --title "WoT Camo Panel <version>" --notes "..."

For WGMods, upload the ZIP (see `wgmods/listing.md`).

## Files

| Path | What it is |
|---|---|
| `src/meta.xml` | mod id (`wot-camo-panel`), version, name, description |
| `src/res/scripts/client/gui/mods/mod_wot_camo_panel.py` | Python: reads the tank, injects the garage panel, opens the battle window, settings |
| `src/res/scripts/client/wot_camo_panel/calc.py` | the formulas, as pure functions (tested in `tests/test_calc.py`) |
| `src/res/gui/gen_resources/wot-camo-panel.json` | registers the battle view `R.mods.wot_camo_panel.views.CamoPanelView` |
| `src/res/gui/gameface/mods/wot-camo-panel/camoPanel/` | the panel UI: `render.js` (markup, fills the panel), `camoPanel.css` (garage look and shared layout, scoped under `.wcp`), `camoBattle.css` (battle look: the thin frame), `camoGarage.js`/`.css` (garage widget), `camoPanel.html`/`.js` (battle view) |
| `build.py` | compiles and packs the .wotmod; `--package` also makes the download ZIP |
| `third_party/openwg-gameface/` | the OpenWG GameFace release bundled in the ZIP, with its licence |
| `docs/calculations.md` | the formulas and how they are applied |
| `docs/development.md` | this page |
| `preview/` | the design preview (`render.ps1`; `settings-mock.html` for the built-in settings view); `readme_images.py` crops the README pictures from game screenshots |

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
- **Garage values:** live from the game's own stats code,
  `VehicleParams(vehicle)`: `invisibilityStillFactor.current`,
  `invisibilityMovingFactor.current` and `circularVisionRadius`. Saved per
  tank in `mods\configs\wot-camo-panel\camo_cache.json` for battle.
- **Battle:** the battle HUD has no page to inject into, so the mod
  registers its own Gameface view and opens it as a small window on
  `WindowLayer.WINDOW` without focus, from `g_playerEvents.onAvatarReady`
  to `onAvatarBecomeNonPlayer`. Ctrl + left mouse down calls the view model
  command `dragStart`; Python then moves the window to the cursor every
  frame until the left button is released, then saves the position. The
  loaded shell comes from `ammo.getCurrentShellCD()` and
  `onCurrentShellChanged`.
- Shell speed: stored speed / `projectileSpeedFactor`, as the garage shows it.
- Positions are saved in `mods\configs\wot-camo-panel\positions.json`.
- **Settings:** with Aslain's Mod Menu installed (`gui.aslainMenu`), the
  mod registers its template there (two columns; Mod Menu wraps the long
  text) and its `enabled` switch hides both panels. izeberg's older
  `gui.modsSettingsApi` window is not used: it cannot wrap text. Without
  Mod Menu the garage panel shows a gear (`wcp-has-settings`); it swaps the
  numbers for a small settings view (`SETTINGS_HTML` in `render.js`, wired
  in `camoGarage.js`), whose changes come back through the `setSetting`
  command and are saved in `mods\configs\wot-camo-panel\settings.json`.
  The built-in view has no on/off switch: the panel would hide its own gear.

Known limit (battle only): the battle panel window is a 256 x 256 surface.
While the cursor is visible (Ctrl in battle), that square can catch clicks
even where the panel is transparent, so keep it off the minimap.

## Sources

- Decompiled client source: https://github.com/IzeBerg/wot-src (branch `EU`)
- Battle window and garage injection patterns:
  https://github.com/drizzer14/moe-calculator (`bridge/battle_view.py`,
  `bridge/gameface_bridge.py`, `gui/mods/mod_moe_calculator.py`)
- Garage stats code: `gui/shared/items_parameters/params.py` (`VehicleParams`)
  and `functions.py` (`getVehicleFactors`) in the client source above

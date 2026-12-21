# WoT Camo Panel

A World of Tanks (PC) mod by [AymanEG](https://github.com/AymanEG). It shows
a small panel for the tank you drive: **how close an enemy can come before
spotting you**, standing and moving, in the open and behind bushes, and
your **unspotted kill range** for each shell.

**Based on iyouxin's Spotting Calculator.** The calculations are the ones in
the Spotting Calculator V5 spreadsheet made for the streamer
[iyouxin](https://www.twitch.tv/iyouxin) (see Credits). This mod brings
that spreadsheet into the game: instead of typing your camo and view range
into a sheet, the panel reads them from your tank and works the numbers out
for you. A test checks the mod against the spreadsheet's own results.

The numbers use your tank's current setup (crew, skills, equipment,
directives, camo paint), not its base stats, and update when you change
equipment. The panel shows in the garage and in battle, styled like the
marks-of-excellence box in each: see-through with a thin frame in battle, a
dark box in the garage.

![The panel and what each part means](docs/images/panel-layout.png)

| In battle, under the MoE box | In the garage |
|---|---|
| ![The panel in a real battle](docs/images/in-battle.png) | ![The panel in the garage](docs/images/panel-garage.png) |

## Download and install

1. **Install the required mod first: OpenWG Gameface**
   (`net.openwg.gameface`). If you use Aslain's modpack you already have
   it. Otherwise get it from https://gitlab.com/openwg/wot.gameface/-/releases
   and install it the same way as below.
2. **Download** `wot-camo-panel_<version>.wotmod` from the
   [latest release](https://github.com/AymanEG/wot-camo-mod/releases/latest)
   (under "Assets").
3. **Find your game folder.** In the Wargaming Game Center: click the gear
   next to the Play button, then "Show in folder". It is often
   `C:\Games\World_of_Tanks_EU` (EU) or `C:\Games\World_of_Tanks` (other
   regions).
4. **Close the game**, then copy the `.wotmod` file into the game folder's
   `mods\<game version>\` folder, for example
   `C:\Games\World_of_Tanks_EU\mods\2.4.2.2\`. The `<game version>` folder
   is the one with the highest number in `mods\`; if `mods\` has no such
   folder yet, the game version is in the game folder's `version.xml`
   (`v.2.4.2.2 ...`), so create a folder with that name.
   Do not unzip the file: the game loads `.wotmod` files as they are.
5. **Start the game.** The panel appears in the garage, under the MoE box.
   Hold Ctrl and drag it to move it.

To **remove** it, delete the `.wotmod` file from `mods\<game version>\`
(and, to forget its saved positions and camo values,
`mods\configs\wot-camo-panel\`).

Built for the EU client 2.4.2.2. **After a game update** the game
uses a new `mods\<game version>\` folder: copy the file into it again (and
check here for a newer release).

## The panel

| Part | What it shows |
|---|---|
| 1. Header | Your tank, and the enemy the ranges assume: one who sees as far as you do (never less than the minimum in the settings, 470 m by default) and has CVS (20%). |
| 2. Spotted at | How close that enemy can come before spotting you, in metres: standing and moving, in the open and behind 25%, 50% and 80% bush. Always between 50 m and 445 m. |
| 3. Unspotted kill | The furthest you can shoot an enemy before you are spotted, in metres: shell speed / 6 - 5, one value per shell. In battle it shows only the shell loaded, for example "Unspotted kill (APCR)". |
| 4. Your tank's values | The inputs: camo standing / moving, view range, shell speeds. Shown so you can check them; can be hidden. |

**Moving the panel:** hold **Ctrl** and drag it. The garage and battle
remember their own position. In the garage the panel shows on the main
garage screen only, and hides while the tank setup is open.

**In battle** the camo and view range come from the garage: the battle
client does not know your crew or equipment, so the mod saves them for
each tank as you leave the garage. A tank you have not opened in the
garage since installing the mod shows "-" until you do.

## Settings

In the garage, open your mod settings menu (Aslain's mod menu or izeberg's
ModsSettingsAPI) and pick **WoT Camo Panel**. Without a mod settings menu
the panel works with the defaults.

| Setting | Default | What it does |
|---|---|---|
| How the panel works | | A short explanation of the numbers and how to move the panel. |
| Minimum enemy view range (m) | 470 | The enemy is assumed to see as far as you do, but never less than this (300 to 600 m). |
| Show current vehicle values | on | Shows or hides part 4, your tank's own values. |
| Spotting rows to show: Open ground, 25% bush, 50% bush, 80% bush | all on | Shows or hides each row of the "Spotted at" table. |

Changes apply at once and are saved.

## How the numbers are calculated

From the Spotting Calculator V5 spreadsheet (see Credits), with the enemy
using CVS in the spotting slot:

    Standing:  ViewRange - (CamoStanding/100 + Bush * 0.8) * (ViewRange - 50)
    Moving:    ViewRange - (CamoMoving/100 * 0.875 + Bush * 0.8) * (ViewRange - 50)
    each kept between 50 m and 445 m
    Unspotted kill:  ShellSpeed / 6 - 5

Bush is 0, 0.25, 0.5 or 0.8. The full notes, with a worked example and the
check against the spreadsheet, are in [docs/calculations.md](docs/calculations.md).

## Fair play

The panel only shows information about your own tank, worked out from
numbers the game itself shows you in the garage. It shows nothing about
enemies.

---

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

**Making a release:** raise `<version>` in `src/meta.xml`, build, then

    gh release create v<version> dist\wot-camo-panel_<version>.wotmod --title "WoT Camo Panel <version>" --notes "..."

## Files

| Path | What it is |
|---|---|
| `src/meta.xml` | mod id (`wot-camo-panel`), version, name, description |
| `src/res/scripts/client/gui/mods/mod_wot_camo_panel.py` | Python: reads the tank, injects the garage panel, opens the battle window, settings |
| `src/res/scripts/client/wot_camo_panel/calc.py` | the formulas, as pure functions (tested in `tests/test_calc.py`) |
| `src/res/gui/gen_resources/wot-camo-panel.json` | registers the battle view `R.mods.wot_camo_panel.views.CamoPanelView` |
| `src/res/gui/gameface/mods/wot-camo-panel/camoPanel/` | the panel UI: `render.js` (markup, fills the panel), `camoPanel.css` (garage look and shared layout, scoped under `.wcp`), `camoBattle.css` (battle look: the thin frame), `camoGarage.js`/`.css` (garage widget), `camoPanel.html`/`.js` (battle view) |
| `build.py` | compiles and packs the .wotmod |
| `docs/calculations.md` | the formulas and how they are applied |
| `preview/` | the design preview; `readme_images.py` makes the README pictures from its renders |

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

## Credits

All credit for the calculations goes to the authors of the Spotting
Calculator V5 spreadsheet, which this mod is based on: made by Infra /
Kaleopan for iyouxin
(https://www.twitch.tv/iyouxin), with testing by Bishox and research on
camo after firing by DarkNinja_, as credited in the spreadsheet.

The garage widget and the battle window are adapted from
[14th_ua's MoE Calculator](https://github.com/drizzer14/moe-calculator).

## License

Use it, download it, change it, share it: just credit
[AymanEG](https://github.com/AymanEG). The parts adapted from 14th_ua's MoE
Calculator keep that mod's terms: credit 14th_ua with a link, and don't sell
it. Details in [LICENSE.md](LICENSE.md).

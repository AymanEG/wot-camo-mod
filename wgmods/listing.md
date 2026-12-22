# WGMods listing: WoT Camo Panel

Text to paste into the "Adding mods" form on https://wgmods.net (modmaker
section). Each field below is one box of the form. Character limits are
checked by `wgmods/check_listing.py`.

## Mod file

wot-camo-panel_0.1.3.zip (in this folder): the mod plus OpenWG GameFace
1.2.2 and Aslain's Mod Menu 2.1.22 with their licence and terms, laid out
as mods\2.4.2.2\. Made by
`build.py --package`; the .wotmod inside is the GitHub release file.

## Game version

2.4.2.2

## Mod version

0.1.3

## Cover image

cover.png

## Mod name

WoT Camo Panel

## Mod description

<!-- field: description, limit 3000 -->
Estimates when the enemy will spot you, for the tank you have selected, in the Garage and live in battle.

WHAT IT SHOWS

Spotted at
An estimate of how close an enemy can come before they spot you, in metres: standing and moving, in the open and behind 25%, 50% and 80% bush. It assumes the enemy sees as far as you do (never less than 470 m, which you can change) and uses the Commander's Vision System (CVS), and that the bush gives exactly that much cover.

Unspotted kill
An estimate of your unspotted kill range: the closest an enemy can be when you kill it and still stay hidden. It comes from your shell speed only (shell speed / 6 - 5 m). In battle it is for the shell you have loaded and changes when you switch shells. In the Garage it lists every shell.

Your tank's own values
Camo standing and moving, view range and shell speed, small at the bottom, so you can check what the numbers are based on. You can hide them.

The numbers use your tank's current setup (crew, skills, equipment, directives, camo paint), not its base stats, and update when you change equipment.

All figures are estimates. In battle the real distance also depends on the enemy's actual view range, crew and equipment, and on the bushes and ground between you.

LOOKS LIKE YOUR MOE BOX

In the Garage the panel is a dark box; in battle it is see-through with a thin frame, to sit nicely next to a Marks of Excellence box. Hold Ctrl and drag it to move it. The Garage and battle each remember their own spot.

SETTINGS

From Mod Menu (included) or your modpack's settings menu: turn the panel on or off, choose which bush rows to show, hide your tank's own values, and set the enemy's minimum view range.

CALCULATIONS

Based on iyouxin's Spotting Calculator V5 spreadsheet (made by Infra / Kaleopan, testing by Bishox, research by DarkNinja_). The mod reads your camo and view range from the game and works the numbers out for you, so you don't have to type them into a sheet. A test checks the mod against the spreadsheet's own results.

FAIR PLAY

The panel shows only information about your own tank, worked out from numbers the game already shows you in the Garage. It shows nothing about enemies.

Free to use, change and include in modpacks with credit to AymanEG. The Garage and battle panel code is adapted from 14th_ua's MoE Calculator. Source code: github.com/AymanEG/wot-camo-mod

In game: AngryMegalodon (EU).

## Installation

<!-- field: installation, limit 1000 -->
INCLUDED
OpenWG GameFace 1.2.2, which the panel needs, and Mod Menu 2.1.22 by Aslain, for its settings window. Modpacks often have them already; the ZIP puts the same files in the same place.

NO OTHER MODS, OR NOT SURE
1. Close World of Tanks.
2. Extract the ZIP into your game folder, for example C:\Games\World_of_Tanks_EU\. Let it replace files if it asks.
3. Start the game. Settings: the Mod Menu button in the Garage, left of the statistics button.

ALREADY HAVE A MODPACK
Copy only wot-camo-panel_0.1.3.wotmod from the ZIP into mods\<version>\. If the panel does not show, extract the whole ZIP as above.

GOOD TO KNOW
- Keep one copy of each mod: delete older Mod Menu or GameFace versions, or the game loads both.
- To update: delete the old wot-camo-panel_*.wotmod first.
- After a game update, move the mods to the new mods\<version>\ folder.

## Current version changes

<!-- field: changes -->
Works on its own: the ZIP now also includes Mod Menu by Aslain, so the settings window works without a modpack. The on/off switch in the settings window now hides the panel. Without Mod Menu, the panel has its own row in the Modifications list that opens its settings.

## Changelogs for the previous versions

Click "Add changelogs" once per version.

Version 0.1.2

Clearer wording in the settings screen: Unspotted kill now says what the number means. After this update your WoT Camo Panel settings go back to the defaults once.

Version 0.1.1

The battle panel now has its own look: see-through with a thin frame, matching the Marks of Excellence box in battle. The Garage keeps the dark box. The Standing and Moving numbers now line up on the right.

Version 0.1.0

First release.

## Categories

User Interface, Stats

## Screenshots (up to 5)

1. screenshots/1-panel-layout.png: what each part of the panel means
2. screenshots/2-in-battle.png: in battle, under the MoE box
3. screenshots/3-shells.png: unspotted kill for AP, APCR and HE
4. screenshots/4-garage.png: in the Garage
5. screenshots/5-settings.png: the settings screen

## Created by

Leave empty (you are the author).

## Information for moderators

<!-- field: moderators, limit 1000 -->
Shows spotting ranges and the unspotted kill range for the player's own tank only, from values the garage already shows (VehicleParams). Nothing about enemies, no network calls, no data sent anywhere. The ZIP bundles the unchanged official OpenWG GameFace 1.2.2 (MIT, gitlab.com/openwg/wot.gameface, licence included), which provides gf_mod_inject and the model.js helper both panels use, and the unchanged official Mod Menu 2.1.22 by Aslain (github.com/Aslain/modmenu, whose README allows passing it on unchanged; terms included) for the settings window. Garage: injected into the garage page with gf_mod_inject. Battle: a small GameFace window. Settings through the ModsSettings API (Mod Menu, or izeberg's window). Saves its settings and camo values in mods\configs\wot-camo-panel\. The Garage and battle panel code is adapted from 14th_ua's MoE Calculator under its terms (credit with a link). Full source: https://github.com/AymanEG/wot-camo-mod

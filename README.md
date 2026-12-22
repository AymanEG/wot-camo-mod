# WoT Camo Panel

A World of Tanks (PC) mod by [AymanEG](https://github.com/AymanEG) that
shows, for the tank you drive:

- **how close an enemy can come before they spot you**, standing still and
  moving, in the open and behind bushes
- **your unspotted kill range:** the closest an enemy can be when you kill
  it and still stay hidden

It reads your tank's real setup (crew, equipment, camo) and updates when
you change it. The numbers come from iyouxin's Spotting Calculator
spreadsheet, so you don't have to type anything into a sheet.

The numbers are estimates. They assume the enemy sees as far as you do
and uses the Commander's Vision System, and that a bush gives exactly
its cover; the unspotted kill range comes from shell speed only. In
battle the real distance also depends on the enemy's actual view range,
crew and equipment, and on the bushes and ground between you.

![The panel and what each part means](docs/images/panel-layout.png)

| In battle | In the garage |
|---|---|
| ![The panel in battle, under the MoE box](docs/images/in-battle.png) | ![The panel in the garage](docs/images/panel-garage.png) |

## Install

Download from the
[latest release](https://github.com/AymanEG/wot-camo-mod/releases/latest)
(under "Assets") or from its [WGMods page](https://wgmods.net/8396/), then
follow **A** or **B**. Close the game first either way.

To find your game folder: in the Game Center, click the gear next to Play,
then "Show in folder". It is usually `C:\Games\World_of_Tanks_EU\`.

### A. No other mods, or you're not sure

1. Download `wot-camo-panel_<version>.zip`.
2. Extract it into your game folder. Let it replace files if it asks.
3. Start the game. The panel shows in the garage and in battle; its
   settings are behind the Mod Menu button in the garage, left of the
   statistics button.

The ZIP holds the panel plus the two mods it uses: **OpenWG GameFace**,
which it needs to show, and **Mod Menu** by Aslain, for its settings. If you
already have them, the ZIP puts the same files in the same place, so this
way is safe with a modpack too.

### B. You already have a modpack (Aslain's or another)

Most modpacks already include GameFace and a settings menu, so the panel
alone is enough:

1. Download `wot-camo-panel_<version>.wotmod`.
2. Put it in `mods\<game version>\` in your game folder (the folder with
   your other `.wotmod` files).
3. Start the game. If the panel does not show, your pack lacks GameFace:
   use **A** instead.

Its settings show in whichever settings menu your pack has (Mod Menu or
the older Mods settings window).

**Good to know**

- Only one copy of each mod: if `mods\<game version>\` ends up with two
  versions of Mod Menu (`aslain.modmenu_*.wotmod`) or `net.openwg\` with
  two of GameFace (`net.openwg.gameface_*.wotmod`), delete the older one.
  The game loads both otherwise.
- Reinstalling or updating a modpack may clear the mods folder. If the
  panel is gone afterwards, install it again.
- **To update:** delete the old `wot-camo-panel_*.wotmod`, then install the
  new one the same way. After a game update, mods go in the new version
  folder in `mods`.
- **To remove:** delete `wot-camo-panel_*.wotmod` from `mods\<game version>\`.

## Use it

- **Move the panel:** hold **Ctrl** and drag it. The garage and battle each
  remember their own spot.
- **In battle** the unspotted kill range is for the shell you have loaded,
  and changes when you switch shells. In the garage it lists every shell.
- **A tank shows "-" in battle?** Select it in the garage once, so the mod
  can read its setup.

![The Executor with AP, APCR and HE loaded](docs/images/shells.png)

## Settings

In the garage, open the mod settings menu (Aslain's mod menu) and pick
**WoT Camo Panel**. You can choose which bush rows to show, hide your tank's
own values, and set the enemy's minimum view range (470 m by default).

![The settings screen](docs/images/settings.png)

## Contact and support

- **In game:** find me as **AngryMegalodon** on the EU server and send me a
  message.
- **Problems or ideas:** open an
  [issue on GitHub](https://github.com/AymanEG/wot-camo-mod/issues).
- **Like the mod?** Donations are welcome:
  [paypal.me/AymanShousha](https://paypal.me/AymanShousha)

## Fair play

The panel shows only information about your own tank, worked out from
numbers the game already shows you in the garage. It shows nothing about
enemies.

## Credits

- The calculations are from the **Spotting Calculator V5** spreadsheet, made
  by Infra / Kaleopan for [iyouxin](https://www.twitch.tv/iyouxin), with
  testing by Bishox and research by DarkNinja_.
- The garage and battle panel code is adapted from
  [14th_ua's MoE Calculator](https://github.com/drizzer14/moe-calculator).
- The download includes [OpenWG GameFace](https://gitlab.com/openwg/wot.gameface)
  by Andrii Andruschyshyn (MIT licence), which the panel runs on, and
  [Mod Menu](https://github.com/Aslain/modmenu) by Aslain for the settings
  window (shared unchanged, as its README allows).

## License

Free to use, change and share: just credit
[AymanEG](https://github.com/AymanEG). The parts adapted from 14th_ua's MoE
Calculator keep that mod's terms (credit 14th_ua with a link, don't sell
it). Details in [LICENSE.md](LICENSE.md).

Building the mod yourself, the formulas and how it works:
[docs/development.md](docs/development.md).

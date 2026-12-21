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

![The panel and what each part means](docs/images/panel-layout.png)

| In battle | In the garage |
|---|---|
| ![The panel in battle, under the MoE box](docs/images/in-battle.png) | ![The panel in the garage](docs/images/panel-garage.png) |

## Install

1. You need **OpenWG Gameface** first. If you use Aslain's modpack, you
   already have it. If not, get it from
   [its download page](https://gitlab.com/openwg/wot.gameface/-/releases).
2. Download `wot-camo-panel_<version>.wotmod` from the
   [latest release](https://github.com/AymanEG/wot-camo-mod/releases/latest)
   (under "Assets").
3. Close the game.
4. Copy the file, without unzipping it, into your game's `mods` folder, in
   the folder with the highest version number, for example
   `C:\Games\World_of_Tanks_EU\mods\2.4.2.2\`.
   To find your game folder: in the Game Center, click the gear next to
   Play, then "Show in folder".
5. Start the game. The panel shows in the garage and in battle.

**To update:** delete the old `.wotmod` file and copy in the new one. After
a game update, copy the file into the new version folder in `mods`.

**To remove:** delete the `.wotmod` file.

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

## License

Free to use, change and share: just credit
[AymanEG](https://github.com/AymanEG). The parts adapted from 14th_ua's MoE
Calculator keep that mod's terms (credit 14th_ua with a link, don't sell
it). Details in [LICENSE.md](LICENSE.md).

Building the mod yourself, the formulas and how it works:
[docs/development.md](docs/development.md).

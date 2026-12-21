# WoT Camo Panel

Ayman's World of Tanks mod (`wot-camo-panel`): a panel for the tank being
played with its spotting ranges and unspotted kill range. A public mod
released on GitHub, not a business project. Read `docs/development.md` for build, tests and how it
works, and `docs/calculations.md` for the formulas (they must keep matching
iyouxin's Spotting Calculator V5).

- Game folder: `C:\Games\World_of_Tanks_EU`. The game runs Python 2.7:
  build with `tools\python27\python.exe build.py` (`--install` copies the
  .wotmod into the game; only works while the game is closed).
  `tools/` is git-ignored: Python 2.7.18 is extracted there from the
  official MSI (`msiexec /a`).
- Tests: `python -m unittest discover -s tests`, under Python 3 and 2.7.
- Before asking Ayman to restart the game, render the design with
  `preview/render.ps1` and show him the picture.
- Follow the patterns of drizzer14/moe-calculator (garage widget injected
  into the garage page; battle in its own window) rather than inventing
  workarounds.
- Read `C:\Games\World_of_Tanks_EU\game.log` for `wot-camo-panel` lines
  when something misbehaves in game.

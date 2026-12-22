# Mod Menu by Aslain (bundled)

`aslain.modmenu_2.1.22.wotmod` is the unchanged official release of Mod Menu
by Aslain. Its README allows passing the file on unchanged ("a mod pack may
include it"); `TERMS.txt` quotes those terms and the project's NOTICE, and
goes in the download ZIP beside the file.

- Source and docs: https://github.com/Aslain/modmenu
- Release: https://github.com/Aslain/modmenu/releases/tag/v2.1.22
- SHA-256: 32087ae6b8f59d1ca1d0889df1a514bebd45525c9e5fb104947ab409e13dce98
  (Aslain's modpack installs a different build of the same version.)

WoT Camo Panel uses it for its settings window (the mod works without it,
with the defaults). It needs OpenWG GameFace 1.1.6 or newer
(`../openwg-gameface`), speaks the ModsSettings API our mod calls
(`gui.aslainMenu`), and stands in for ModsList API, so neither izeberg's
ModsSettings API nor poliroid's ModsList API is needed. `build.py --package`
puts it in the same place as Aslain's modpack does.

To update it: download the new `.wotmod` from the releases page, replace the
file here, and update `BUNDLED` in `build.py`, the version in `TERMS.txt` and
the hash above.

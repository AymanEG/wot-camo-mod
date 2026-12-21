# OpenWG GameFace (bundled)

`net.openwg.gameface_1.2.2.wotmod` is the unchanged official release of
OpenWG GameFace by Andrii Andruschyshyn, MIT licence (`LICENSE`).

- Source: https://gitlab.com/openwg/wot.gameface
- Release: https://gitlab.com/openwg/wot.gameface/-/releases/v1.2.2
- SHA-256: 2bb65f28663e3ab34b5a1102a1bbd1f6e17a65e1f6a898a8645c4ab732b50184

WoT Camo Panel needs it: the garage panel is injected with its
`openwg_gameface.gf_mod_inject`, and both panels import its
`res/gui/gameface/mods/libs/model.js`. `build.py --package` puts it, with its
licence, in the download ZIP (WGMods asked for it to be bundled). Players who
already have GameFace, for example from Aslain's modpack, get the same file
in the same place.

To update it: download the new `.wotmod` from the releases page, replace the
file here, and update `GAMEFACE` in `build.py` and the hash above.

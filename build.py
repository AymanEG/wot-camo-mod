# -*- coding: utf-8 -*-
"""Build the .wotmod from src/, and optionally install it into the game.

    tools\\python27\\python.exe build.py            build dist/<id>_<version>.wotmod
    tools\\python27\\python.exe build.py --install  build, then copy into the game
    tools\\python27\\python.exe build.py --package  also dist/<id>_<version>.zip, the
        download for players: the mod plus OpenWG GameFace and Aslain's
        Mod Menu (third_party/)

The game folder is C:\\Games\\World_of_Tanks_EU unless the WOT_GAME
environment variable names another one.

Must run under Python 2.7: the game loads .pyc files and bytecode is tied to
the Python version. The .wotmod is a ZIP with no compression (WoT rejects
compressed ones) holding meta.xml and res/, with .py compiled to .pyc.
"""
from __future__ import print_function

import os
import re
import shutil
import sys
import zipfile
import py_compile

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'src')
DIST = os.path.join(ROOT, 'dist')
GAME = os.environ.get('WOT_GAME', r'C:\Games\World_of_Tanks_EU')
FIXED_DATE = (1980, 1, 1, 0, 0, 0)
# Official releases bundled, unchanged, in the download ZIP, each with its
# licence: (folder in third_party/, file, its licence or terms there, folder
# under mods/<game version>/).
# The places match Aslain's modpack, so a player who has them gets the same
# file in the same place.
BUNDLED = [
    ('openwg-gameface', 'net.openwg.gameface_1.2.2.wotmod', 'LICENSE', 'net.openwg/'),
    ('aslain-modmenu', 'aslain.modmenu_2.1.22.wotmod', 'TERMS.txt', ''),
]


def read_meta():
    with open(os.path.join(SRC, 'meta.xml')) as fh:
        text = fh.read()
    mod_id = re.search(r'<id>\s*([^<\s]+)\s*</id>', text).group(1)
    version = re.search(r'<version>\s*([^<\s]+)\s*</version>', text).group(1)
    return mod_id, version


def game_version():
    with open(os.path.join(GAME, 'version.xml')) as fh:
        text = fh.read()
    return re.search(r'<version>\s*v\.([0-9.]+)', text).group(1)


def collect():
    """Yield (archive path, bytes) for every file to pack, sorted."""
    entries = [('meta.xml', os.path.join(SRC, 'meta.xml'))]
    res = os.path.join(SRC, 'res')
    for dirpath, dirs, files in os.walk(res):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        for name in files:
            if name.endswith('.pyc'):
                continue
            full = os.path.join(dirpath, name)
            arc = os.path.relpath(full, SRC).replace(os.sep, '/')
            entries.append((arc, full))
    for arc, full in sorted(entries):
        if arc.endswith('.py'):
            pyc = full + 'c'
            py_compile.compile(full, cfile=pyc, dfile=arc, doraise=True)
            with open(pyc, 'rb') as fh:
                data = fh.read()
            os.remove(pyc)
            yield arc + 'c', data
        else:
            with open(full, 'rb') as fh:
                yield arc, fh.read()


def build():
    mod_id, version = read_meta()
    if not os.path.isdir(DIST):
        os.makedirs(DIST)
    out = os.path.join(DIST, '%s_%s.wotmod' % (mod_id, version))
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_STORED) as zf:
        for arc, data in collect():
            info = zipfile.ZipInfo(arc, date_time=FIXED_DATE)
            info.compress_type = zipfile.ZIP_STORED
            info.external_attr = 0o644 << 16
            zf.writestr(info, data)
    print('Built', out)
    return mod_id, out


def install(mod_id, wotmod):
    target_dir = os.path.join(GAME, 'mods', game_version())
    if not os.path.isdir(target_dir):
        sys.exit('Game mods folder not found: %s' % target_dir)
    # Remove older versions of this mod so only one loads.
    for name in os.listdir(target_dir):
        if name.startswith(mod_id + '_') and name.endswith('.wotmod'):
            os.remove(os.path.join(target_dir, name))
    shutil.copy2(wotmod, target_dir)
    print('Installed into', target_dir)


def package(mod_id, wotmod):
    """The download ZIP: the mod plus the mods it needs (BUNDLED), laid out
    as the game folder's mods/<game version>/, so players extract it into
    the game folder and the mod works on its own."""
    version = os.environ.get('WOT_VERSION') or game_version()
    _, mod_version = read_meta()
    out = os.path.join(DIST, '%s_%s.zip' % (mod_id, mod_version))
    base = 'mods/%s/' % version
    files = [(base + os.path.basename(wotmod), wotmod)]
    for folder, name, licence, sub in BUNDLED:
        src = os.path.join(ROOT, 'third_party', folder)
        if not os.path.isfile(os.path.join(src, name)):
            sys.exit('Bundled mod not found: %s' % os.path.join(src, name))
        files.append((base + sub + name, os.path.join(src, name)))
        files.append((base + sub + name.rsplit('_', 1)[0] + '_LICENSE.txt',
                      os.path.join(src, licence)))
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zf:
        for arc, full in files:
            info = zipfile.ZipInfo(arc, date_time=FIXED_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            with open(full, 'rb') as fh:
                zf.writestr(info, fh.read())
    print('Packaged', out)
    return out


def main():
    if sys.version_info[:2] != (2, 7):
        sys.exit('Run with Python 2.7 (tools\\python27\\python.exe), got %d.%d'
                 % sys.version_info[:2])
    mod_id, out = build()
    if '--package' in sys.argv:
        package(mod_id, out)
    if '--install' in sys.argv:
        install(mod_id, out)


if __name__ == '__main__':
    main()

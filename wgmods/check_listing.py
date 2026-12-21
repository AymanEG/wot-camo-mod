"""Check the WGMods listing fields against the form's limits and the images
against its size rules. Usage: python wgmods/check_listing.py"""
import os
import re
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
text = open(os.path.join(HERE, 'listing.md'), encoding='utf-8').read()
for name, limit in re.findall(r'<!-- field: (\w+)(?:, limit (\d+))? -->', text):
    body = text.split('<!-- field: %s' % name)[1].split('-->', 1)[1].split('\n## ')[0].strip()
    ok = not limit or len(body) <= int(limit)
    print('%-12s %5d chars%s %s' % (name, len(body), ' / ' + limit if limit else '', 'ok' if ok else 'TOO LONG'))
for path in ['cover.png'] + ['screenshots/' + f for f in sorted(os.listdir(os.path.join(HERE, 'screenshots')))]:
    full = os.path.join(HERE, path)
    w, h = Image.open(full).size
    mb = os.path.getsize(full) / 1048576.0
    ok = mb <= 4 and (path != 'cover.png' or (w >= 302 and h >= 170))
    print('%-28s %4dx%-4d %.2f MB %s' % (path, w, h, mb, 'ok' if ok else 'CHECK'))

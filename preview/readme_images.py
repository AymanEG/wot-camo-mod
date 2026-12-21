"""Make the README pictures in docs/images/ (Python 3 with Pillow).

Run preview/render.ps1 first: this crops its renders in preview/out/.
  panel-layout.png  the battle panel with what each part means
  panel-garage.png  the garage look, under the MoE box
  in-battle.png     a real in-game screenshot (the game's screenshots folder)

Usage: python preview/readme_images.py [battle screenshot]
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
IMAGES = os.path.join(HERE, '..', 'docs', 'images')
SHOTS = 'C:/Games/World_of_Tanks_EU/screenshots'
FONTS = 'C:/Windows/Fonts'

BG = (24, 24, 24)
GOLD = (232, 186, 64)
WHITE = (255, 255, 255)
GREY = (190, 190, 190)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def layout():
    # closeup.png is the battle scene at 2x: the panel starts at x 150, y 30.
    panel = Image.open(os.path.join(OUT, 'closeup.png')).convert('RGB').crop((130, 10, 550, 485))
    im = Image.new('RGB', (900, panel.height + 30), BG)
    im.paste(panel, (15, 15))
    draw = ImageDraw.Draw(im)
    bold, regular = font('segoeuib.ttf', 18), font('segoeui.ttf', 17)
    # (number, y of the panel part, y of the note, title, text lines).
    notes = [
        (1, 68, 56, 'Tank, and the enemy assumed:', ['your view range (min. 470 m), CVS']),
        (2, 210, 198, 'Spotted at, in metres:', ['how close an enemy can come before', 'spotting you, standing or moving']),
        (3, 365, 318, 'Unspotted kill, in metres:', ['one value per shell (loaded shell', 'only in battle)']),
        (4, 432, 410, "Your tank's own values:", ['camo, view range, shell speeds', '(can be hidden in the settings)']),
    ]
    x_line, x_dot, x_text = 450, 490, 515
    for number, y, top, title, lines in notes:
        draw.line((x_line, y, x_dot - 12, top + 12), fill=GOLD, width=2)
        draw.ellipse((x_dot - 12, top, x_dot + 12, top + 24), fill=GOLD)
        draw.text((x_dot, top + 12), str(number), fill=BG, font=bold, anchor='mm')
        draw.text((x_text, top), title, fill=WHITE, font=bold)
        for i, line in enumerate(lines):
            draw.text((x_text, top + 25 + 21 * i), line, fill=GREY, font=regular)
    im.save(os.path.join(IMAGES, 'panel-layout.png'))


def garage():
    # garage-closeup.png at 2x: the MoE box above, the panel under it.
    shot = Image.open(os.path.join(OUT, 'garage-closeup.png')).convert('RGB')
    shot.crop((100, 0, 540, 720)).save(os.path.join(IMAGES, 'panel-garage.png'))


def in_battle(path):
    # The MoE box and the panel, where Ayman placed them, at 2x. The crop
    # stops left of the minimap and holds no player names.
    shot = Image.open(path).convert('RGB').crop((1185, 560, 1400, 860))
    shot.resize((shot.width * 2, shot.height * 2), Image.LANCZOS).save(
        os.path.join(IMAGES, 'in-battle.png'))


if __name__ == '__main__':
    layout()
    garage()
    in_battle(sys.argv[1] if len(sys.argv) > 1 else os.path.join(SHOTS, 'shot_010.jpg'))
    print('Saved pictures in', os.path.normpath(IMAGES))

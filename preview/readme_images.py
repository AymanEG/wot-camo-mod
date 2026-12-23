"""Make the README pictures in docs/images/ from real game screenshots
(Python 3 with Pillow). Crops stay clear of player names and the minimap.

  panel-layout.png  the battle panel with what each part means
  in-battle.png     the battle panel under the MoE box
  panel-garage.png  the garage panel
  shells.png        one tank with AP, APCR and HE loaded
  settings.png      the mod settings screen in Mod Menu
  settings-builtin.png  the built-in settings (the gear), without Mod Menu

Usage: python preview/readme_images.py
The screenshots are the game's (C:/Games/World_of_Tanks_EU/screenshots);
after a design change, take new ones and update SHOTS and the crop boxes.
"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
IMAGES = os.path.join(HERE, '..', 'docs', 'images')
SCREENSHOTS = 'C:/Games/World_of_Tanks_EU/screenshots'
FONTS = 'C:/Windows/Fonts'

# Which screenshot each picture comes from (1920 x 1080, game version 2.4.2.2).
SHOTS = {
    'battle': 'shot_016.jpg',    # Szakal, tank values on
    'layout': 'shot_017.jpg',    # the same, grass behind the tank values
    'garage': 'shot_014.jpg',    # AS-XX 40 t, all values on
    'settings': 'shot_027.jpg',  # the WoT Camo Panel page of the mod menu (0.1.2 text)
    'builtin': 'shot_034.jpg',   # Pz. V/IV, the gear settings open (0.1.4, no Mod Menu)
}
# Executor in one battle, with each shell loaded in turn, tank values off.
SHELL_SHOTS = [('AP loaded', 'shot_025.jpg'), ('APCR loaded', 'shot_024.jpg'), ('HE loaded', 'shot_026.jpg')]

BG = (24, 24, 24)
GOLD = (232, 186, 64)
WHITE = (255, 255, 255)
GREY = (190, 190, 190)


def shot(name, box, scale=1.0):
    image = Image.open(os.path.join(SCREENSHOTS, SHOTS[name])).convert('RGB').crop(box)
    if scale != 1.0:
        size = (round(image.width * scale), round(image.height * scale))
        image = image.resize(size, Image.LANCZOS)
    return image


def save(image, name):
    image.save(os.path.join(IMAGES, name))


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def layout():
    panel = shot('layout', (1182, 674, 1398, 892), 2)
    im = Image.new('RGB', (panel.width + 470, panel.height + 30), BG)
    im.paste(panel, (15, 15))
    draw = ImageDraw.Draw(im)
    bold, regular = font('segoeuib.ttf', 18), font('segoeui.ttf', 17)
    # (number, y of the panel part, y of the note, title, text lines).
    notes = [
        (1, 60, 30, 'Tank, and the enemy assumed:', ['your view range (min. 470 m), with CVS']),
        (2, 190, 140, 'Spotted at, in metres:', ['how close an enemy can come before', 'they spot you, standing or moving']),
        (3, 340, 262, 'Unspotted kill, in metres:', ['the closest an enemy can be when you', 'kill it and still stay hidden (loaded shell)']),
        (4, 392, 370, "Your tank's own values:", ['camo, view range, shell speed', '(can be hidden in the settings)']),
    ]
    x_line = panel.width + 25
    x_dot, x_text = x_line + 40, x_line + 65
    for number, y, top, title, lines in notes:
        draw.line((x_line, y, x_dot - 12, top + 12), fill=GOLD, width=2)
        draw.ellipse((x_dot - 12, top, x_dot + 12, top + 24), fill=GOLD)
        draw.text((x_dot, top + 12), str(number), fill=BG, font=bold, anchor='mm')
        draw.text((x_text, top), title, fill=WHITE, font=bold)
        for i, line in enumerate(lines):
            draw.text((x_text, top + 25 + 21 * i), line, fill=GREY, font=regular)
    save(im, 'panel-layout.png')


def shells():
    # The same tank with each shell loaded: only the unspotted kill changes.
    scale, gap, head = 1.5, 16, 40
    crops = []
    for label, name in SHELL_SHOTS:
        image = Image.open(os.path.join(SCREENSHOTS, name)).convert('RGB').crop((1182, 674, 1398, 862))
        crops.append((label, image.resize((round(image.width * scale), round(image.height * scale)), Image.LANCZOS)))
    width = sum(c.width for _, c in crops) + gap * (len(crops) + 1)
    im = Image.new('RGB', (width, crops[0][1].height + head + gap), BG)
    draw = ImageDraw.Draw(im)
    x = gap
    for label, crop in crops:
        draw.text((x + crop.width // 2, head // 2 + 4), label, fill=WHITE, font=font('segoeuib.ttf', 18), anchor='mm')
        im.paste(crop, (x, head))
        x += crop.width + gap
    save(im, 'shells.png')


if __name__ == '__main__':
    layout()
    save(shot('battle', (1180, 560, 1405, 895), 2), 'in-battle.png')
    save(shot('garage', (585, 120, 805, 360), 2), 'panel-garage.png')
    shells()
    save(shot('settings', (335, 125, 1290, 490), 0.9), 'settings.png')
    save(shot('builtin', (620, 122, 832, 365), 2), 'settings-builtin.png')
    print('Saved pictures in', os.path.normpath(IMAGES))

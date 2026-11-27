"""Builds thumbnail.png (144 x 144, shown in Factorio's mod list and on the mod portal):
a spaceship seen from above with space buildings on board.

Usage: python3 dev/make_thumbnail.py OUTPUT.png     (needs `pip install pillow`)
"""
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

SIZE, S = 144, 4                       # final size, supersampling
W, H = 19, 23                          # ship size in tiles
T = 5.4 * S                            # pixels per tile at the supersampled size
ox = (SIZE * S - W * T) / 2
oy = (SIZE * S - H * T) / 2 - 4 * S    # a little high, leaving room for the exhaust

FLOOR = (62, 68, 84, 255)
WALL = (168, 176, 194, 255)
BASE = (38, 42, 54, 255)               # the dark footprint under each building


def half_width(y):
    """Half the hull's width in tiles on row y: a tapered nose, a straight body, a narrower tail."""
    if y < 6:
        return 2.5 + y * 1.2
    if y >= H - 2:
        return 7.5
    return 9.5


def inside(x, y):
    return 0 <= y < H and abs(x + 0.5 - W / 2) < half_width(y)


img = Image.new("RGBA", (SIZE * S, SIZE * S), (18, 20, 28, 255))
d = ImageDraw.Draw(img)
random.seed(11)
for _ in range(70):
    x, y, b = random.random() * SIZE * S, random.random() * SIZE * S, random.randint(70, 190)
    r = random.choice([1, 1, 1, 2]) * S / 3
    d.ellipse([x - r, y - r, x + r, y + r], fill=(b, b, min(255, b + 30), 255))


def box(x, y, w, h, inset=0.0):
    return [ox + x * T + inset, oy + y * T + inset, ox + (x + w) * T - inset - 1, oy + (y + h) * T - inset - 1]


def rect(x, y, w, h, colour, inset=0.0):
    d.rectangle(box(x, y, w, h, inset), fill=colour)


def disc(cx, cy, r, colour):
    d.ellipse([ox + (cx - r) * T, oy + (cy - r) * T, ox + (cx + r) * T, oy + (cy + r) * T], fill=colour)


# Engine exhaust, drawn first so the hull sits on top of it.
engines = [4.5, 9.5, 14.5]
glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
for ex in engines:
    cx, top = ox + ex * T, oy + H * T
    gd.polygon([(cx - 1.3 * T, top), (cx + 1.3 * T, top), (cx, top + 4.6 * T)], fill=(255, 150, 40, 255))
    gd.polygon([(cx - 0.7 * T, top), (cx + 0.7 * T, top), (cx, top + 2.8 * T)], fill=(255, 240, 200, 255))
img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(2.2 * S)))
d = ImageDraw.Draw(img)

# Hull: floor everywhere inside, walls where a tile touches the outside.
for y in range(H):
    for x in range(W):
        if inside(x, y):
            edge = not all(inside(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            rect(x, y, 1, 1, WALL if edge else FLOOR)

# Light from the buildings, blurred onto the floor.
glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.rectangle(box(2, 9, 6, 6), fill=(255, 60, 170, 150))      # material fabricator
gd.rectangle(box(11, 9, 6, 6), fill=(90, 220, 255, 110))     # space science lab
gd.rectangle(box(11, 16, 5, 4), fill=(170, 110, 255, 120))   # plasma generator
img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(1.6 * S)))
d = ImageDraw.Draw(img)

# Telescope in the nose: a dish seen from above.
rect(6.5, 2.5, 6, 6, BASE, inset=S)
disc(9.5, 5.5, 2.5, (150, 160, 182, 255))
disc(9.5, 5.5, 1.9, (60, 70, 96, 255))
disc(9.5, 5.5, 1.1, (96, 150, 220, 255))
disc(9.5, 5.5, 0.4, (235, 240, 250, 255))

# Material fabricator: a glowing magenta grid.
rect(2, 9, 6, 6, BASE, inset=S)
for gy in range(3):
    for gx in range(3):
        rect(2.75 + gx * 1.55, 9.75 + gy * 1.55, 1.4, 1.4, (255, 70, 175, 255))
        rect(2.75 + gx * 1.55, 9.75 + gy * 1.55, 1.4, 1.4, (255, 170, 220, 255), inset=1.3 * S)

# Space science lab: a pale dome.
rect(11, 9, 6, 6, BASE, inset=S)
disc(14, 12, 2.3, (70, 180, 215, 255))
disc(14, 12, 1.5, (150, 225, 245, 255))
disc(13.5, 11.5, 0.5, (240, 250, 255, 255))

# Growth facility: green beds.
rect(3, 16, 5, 4, BASE, inset=S)
for gx in range(3):
    rect(3.6 + gx * 1.35, 16.6, 1.0, 2.8, (80, 190, 90, 255))

# Plasma generator: a violet core.
rect(11, 16, 5, 4, BASE, inset=S)
d.ellipse(box(11.7, 16.6, 3.6, 2.8), fill=(150, 90, 235, 255))
d.ellipse(box(12.6, 17.2, 1.8, 1.6), fill=(225, 200, 255, 255))

# Console between them, and the engines along the tail.
rect(8.5, 16.5, 2, 3, (70, 140, 215, 255), inset=S)
for ex in engines:
    rect(ex - 1.5, H - 2.6, 3, 2.6, (200, 66, 66, 255), inset=S)

img.resize((SIZE, SIZE), Image.LANCZOS).convert("RGB").save(sys.argv[1])

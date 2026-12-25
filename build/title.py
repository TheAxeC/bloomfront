# Draws the title on the two images of the itch.io page.
#
#   python3 build/title.py
#
# Reads screenshots/settlement.png and writes screenshots/itch-cover.png and
# screenshots/itch-start.png. Requires Python 3 and Pillow. The game does not
# use this.
import random
from pathlib import Path

from PIL import Image, ImageFilter

SHOTS = Path(__file__).resolve().parent.parent / "screenshots"

GLYPHS = {
    "b": "XX....|XX....|XXXXX.|XX..XX|XX..XX|XX..XX|XXXXX.",
    "l": "XX|XX|XX|XX|XX|XX|XX",
    "o": "......|......|.XXXX.|XX..XX|XX..XX|XX..XX|.XXXX.",
    "m": "........|........|XXXXXXX.|XX.XX.XX|XX.XX.XX|XX.XX.XX|XX.XX.XX",
    "f": "..XXX|.XX..|XXXXX|.XX..|.XX..|.XX..|.XX..",
    "r": ".....|.....|XX.XX|XXXXX|XX...|XX...|XX...",
    "n": "......|......|XXXXX.|XX..XX|XX..XX|XX..XX|XX..XX",
    "t": ".....|.XX..|XXXXX|.XX..|.XX..|.XX..|..XXX",
}
CELL = 4     # pixels to a glyph cell
DEPTH = 5    # how far the letters reach back
MARGIN = 8
HEADROOM = 6 # room above the letters for the grass

FACE_TOP, FACE_BOTTOM = (255, 190, 214), (236, 98, 152)
GRASS, GRASS_LIGHT, GRASS_DARK = (122, 170, 76, 255), (150, 190, 96, 255), (92, 126, 60, 255)


def draw_title(text):
    cells, x = [], 0
    for char in text:
        rows = GLYPHS[char].split("|")
        cells += [(x + k, r) for r, row in enumerate(rows) for k, c in enumerate(row) if c == "X"]
        x += len(rows[0]) + 1
    size = ((x - 1) * CELL + DEPTH + 2 * MARGIN, 7 * CELL + DEPTH + 2 * MARGIN + HEADROOM)
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    px = img.load()
    face = {(MARGIN + a * CELL + u, MARGIN + HEADROOM + b * CELL + v)
            for a, b in set(cells) for u in range(CELL) for v in range(CELL)}

    # The sides, from the back to the front, down and to the right.
    for k in range(DEPTH, 0, -1):
        for u, v in face:
            px[u + k, v + k] = (120, 44, 84, 255) if (u + 1, v) in face else (86, 30, 64, 255)

    # The face, light at the top like a spire, with a little noise.
    top, bottom = min(v for _, v in face), max(v for _, v in face)
    rng = random.Random(5)
    for u, v in face:
        t, noise = (v - top) / (bottom - top), rng.choice((0, 0, 0, 0, -8, 6))
        px[u, v] = tuple(min(255, int(a + (b - a) * t) + noise) for a, b in zip(FACE_TOP, FACE_BOTTOM)) + (255,)
    for u, v in face:
        if (u, v - 1) not in face:
            px[u, v] = (255, 236, 243, 255)
        elif (u - 1, v) not in face:
            px[u, v] = (255, 205, 224, 255)

    # Grass on every edge open to the sky, then flowers in it.
    edge = [(u, v) for u, v in face if not any((u, v - q) in face for q in range(1, 14))]
    for u, v in edge:
        px[u, v], px[u, v + 1] = (122, 160, 76, 255), GRASS_DARK
        if rng.random() < .45:
            px[u, v + 2] = GRASS_DARK
        if rng.random() < .5:
            for q in range(1, rng.choice((2, 3, 3, 4))):
                px[u, v - q] = rng.choice((GRASS, GRASS_LIGHT))
    for u, v in random.Random(3).sample(sorted(edge), 12):
        px[u, v - 1] = px[u, v - 2] = GRASS_DARK
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            px[u + a, v - 3 + b] = (255, 150, 190, 255)
        px[u, v - 3] = (255, 240, 170, 255)

    outlined = Image.new("RGBA", size, (0, 0, 0, 0))
    outlined.paste((30, 16, 30, 255), mask=img.getchannel("A").filter(ImageFilter.MaxFilter(3)))
    outlined.alpha_composite(img)
    return outlined


def place(title, crop, size, scale, y, name):
    back = Image.open(SHOTS / "settlement.png").convert("RGB").crop(crop).resize(size, Image.LANCZOS).convert("RGBA")
    title = title.resize((title.width * scale, title.height * scale), Image.NEAREST)
    x = (size[0] - title.width) // 2
    shadow = Image.new("RGBA", size, (0, 0, 0, 0))
    shadow.paste((8, 10, 18, 190), (x, y + 8), title.getchannel("A"))
    back.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(12)))
    back.alpha_composite(title, (x, y))
    back.convert("RGB").save(SHOTS / name)


# Each crop leaves the game's own text out of the picture.
title = draw_title("bloomfront")
place(title, (360, 36, 1160, 671), (1260, 1000), 4, 18, "itch-cover.png")
place(title, (300, 95, 1323, 670), (1280, 720), 3, 0, "itch-start.png")

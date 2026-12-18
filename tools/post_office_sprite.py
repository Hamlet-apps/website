"""Draws the Post Office building for the village map (static/img/village/post-office.png).

Not a house: a pillar box big enough to walk into, with a letter stuck in its slot, next to
two parcels the size of sheds, tied with string and stamped. A paper plane sits on the mast
on top; the map launches its planes from there (see MAST below and `flights` in
VillageMap.svelte). Needs Pillow.  Run:  python3 tools/post_office_sprite.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

W, H = 150, 132
INK = (44, 36, 48, 255)
RED, RED_L, RED_D, RED_DD = (222, 96, 64, 255), (242, 134, 96, 255), (186, 70, 50, 255), (150, 52, 42, 255)
TEAL, TEAL_D, TEAL_DD, TEAL_L, TEAL_HI = (11, 122, 133, 255), (8, 94, 102, 255), (6, 72, 80, 255), (40, 150, 160, 255), (96, 190, 196, 255)
CREAM, CREAM_D = (255, 243, 222, 255), (228, 210, 180, 255)
PEACH, PEACH_D, PEACH_DD = (255, 210, 181, 255), (238, 162, 120, 255), (214, 128, 90, 255)
KRAFT, KRAFT_L, KRAFT_D, KRAFT_DD = (206, 160, 108, 255), (226, 184, 130, 255), (176, 130, 86, 255), (146, 104, 68, 255)
STONE, STONE_D, STONE_L = (170, 166, 158, 255), (126, 122, 118, 255), (206, 201, 193, 255)
GLOW, GLOW_D = (255, 214, 130, 255), (240, 180, 100, 255)
WOOD, WOOD_D = (122, 90, 60, 255), (92, 66, 46, 255)
SACK, SACK_D = (226, 206, 160, 255), (190, 168, 122, 255)
WHITE = (250, 250, 244, 255)
DARK = (58, 40, 44, 255)

# Where the paper planes leave, in sprite pixels: the top of the mast.
MAST = (96, 1)

img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(img)


def px(x, y, colour):
    if 0 <= x < W and 0 <= y < H:
        img.putpixel((int(x), int(y)), colour)


def poly(points, fill, outline=INK):
    d.polygon(points, fill=fill, outline=outline)


# ---- parcels: boxes seen from above at an angle, 2 across for every 1 down -----------------
class Parcel:
    def __init__(self, x, y, a, b, h, left, right, top):
        """(x, y) is the near bottom corner; a and b are the sides running back from it."""
        self.x, self.y, self.a, self.b, self.h = x, y, a, b, h
        poly([(x - a, y - a // 2), (x, y), (x, y - h), (x - a, y - a // 2 - h)], left)
        poly([(x, y), (x + b, y - b // 2), (x + b, y - b // 2 - h), (x, y - h)], right)
        poly([(x - a, y - a // 2 - h), (x, y - h), (x + b, y - b // 2 - h), (x + b - a, y - b // 2 - a // 2 - h)], top)

    def left(self, u, z):
        """A point on the left face: u back from the near corner, z up."""
        return (self.x - u, self.y - u // 2 - z)

    def right(self, u, z):
        return (self.x + u, self.y - u // 2 - z)

    def top(self, u, v):
        """A point on the lid: u back along the left side, v back along the right side."""
        return (self.x - u + v, self.y - self.h - u // 2 - v // 2)

    def string(self, colour, shade):
        """String tied both ways round, crossing on the lid."""
        a, b, h = self.a, self.b, self.h
        for z in range(1, h):
            px(*self.left(a // 2, z), colour), px(*self.right(b // 2, z), shade)
        for v in range(1, b):
            px(*self.top(a // 2, v), colour)
        for u in range(1, a):
            px(*self.top(u, b // 2), colour)
        cx, cy = self.top(a // 2, b // 2)
        for x, y in [(-2, -2), (-1, -2), (-3, -1), (2, -2), (1, -2), (3, -1), (0, -1), (-2, 0), (2, 0)]:
            px(cx + x, cy + y, colour)                        # the bow
        px(cx, cy, shade)


# the big one, in brown paper: the sorting room
big = Parcel(44, 104, 30, 22, 24, KRAFT, KRAFT_D, KRAFT_L)
for u in range(1, 30):                                        # a worn edge along the bottom
    px(*big.left(u, 1), KRAFT_D)
for u in range(1, 22):
    px(*big.right(u, 1), KRAFT_DD)
big.string(CREAM, CREAM_D)
# a stamp and a postmark in the corner of the left face
for u in range(3, 11):
    for z in range(14, 22):
        px(*big.left(u, z), CREAM if u in (3, 10) or z in (14, 21) else TEAL)
px(*big.left(6, 17), PEACH), px(*big.left(7, 17), PEACH), px(*big.left(6, 18), PEACH), px(*big.left(7, 18), PEACH)
for z in (16, 18, 20):
    for u in range(11, 14):
        px(*big.left(u, z + (u % 2)), INK)
# the address, written large
for z, n in ((9, 9), (6, 7), (3, 8)):
    for u in range(19, 19 + n):
        px(*big.left(u, z), KRAFT_DD)
# a hatch cut into the right face, lit from inside
for u in range(13, 20):
    for z in range(1, 13):
        edge = u in (13, 19) or z == 12
        px(*big.right(u, z), INK if edge else (GLOW if z > 5 else GLOW_D))
for u in range(14, 19):
    px(*big.right(u, 6), INK)
px(*big.right(16, 13), INK), px(*big.right(15, 13), INK), px(*big.right(17, 13), INK)

# the small one on top, in peach paper with teal ribbon, set down a little askew
small = Parcel(42, 78, 18, 14, 13, PEACH, PEACH_D, (255, 226, 204, 255))
small.string(TEAL, TEAL_D)
for u in range(11, 16):                                       # a little round window
    for z in range(4, 10):
        if (u, z) not in ((11, 4), (15, 4), (11, 9), (15, 9)):
            px(*small.left(u, z), INK if u in (11, 15) or z in (4, 9) else GLOW)

# ---- the pillar box ------------------------------------------------------------------------
CX, BASE, RX, RY, TALL = 96, 98, 24, 12, 58
TOP = BASE - TALL


def band(t):
    """The body's colour across its width, t from -1 (left edge) to 1: lit from the left."""
    if t < -0.82:
        return RED
    if t < -0.38:
        return RED_L
    if t < 0.34:
        return RED
    if t < 0.74:
        return RED_D
    return RED_DD


def edge_at(dx, rx=RX, ry=RY):
    """How far the round wall drops below its centre line at dx across."""
    return int(round(ry * (1 - (dx / rx) ** 2) ** 0.5)) if abs(dx) <= rx else 0


for dx in range(-RX, RX + 1):
    drop = edge_at(dx)
    x = CX + dx
    for y in range(TOP, BASE + drop + 1):
        px(x, y, band(dx / RX))
    px(x, BASE + drop + 1, INK)
for y in range(TOP, BASE + 1):
    px(CX - RX - 1, y, INK), px(CX + RX + 1, y, INK)


def hoop(z, tall, colours, bulge=0):
    """A band round the body at height z, following its curve."""
    for dx in range(-RX - bulge, RX + bulge + 1):
        drop = edge_at(dx, RX + bulge, RY)
        x = CX + dx
        t = dx / (RX + bulge)
        colour = colours[0] if t < -0.38 else colours[1] if t < 0.34 else colours[2]
        for k in range(tall):
            px(x, BASE - z + drop - k, colour)
        if bulge:
            px(x, BASE - z + drop + 1, INK), px(x, BASE - z + drop - tall, INK)
    if bulge:
        for k in range(-1, tall + 1):
            px(CX - RX - bulge - 1, BASE - z - k, INK), px(CX + RX + bulge + 1, BASE - z - k, INK)


# a dark plinth, then a moulded band low down and another under the cap
hoop(0, 5, (RED_D, RED_DD, (120, 44, 38, 255)))
hoop(7, 2, (RED_D, RED_DD, RED_DD))
hoop(46, 2, (RED_D, RED_DD, RED_DD))

# the slot, wide and dark, with the glow of the sorting room inside and a letter stuck in it
for dx in range(-15, 16):
    drop = edge_at(dx)
    for k in range(7):
        y = BASE - 36 + drop - k
        inside = 0 < k < 6 and abs(dx) < 15
        px(CX + dx, y, (GLOW_D if k < 3 else DARK) if inside else INK)
for dx in range(-16, 17):                                     # the slot's lip
    px(CX + dx, BASE - 43 + edge_at(dx), CREAM_D if dx > 6 else CREAM)
letter = [(CX - 12, BASE - 26), (CX + 6, BASE - 22), (CX + 9, BASE - 33), (CX - 9, BASE - 37)]
poly(letter, WHITE)
d.line([letter[0], (CX - 1, BASE - 31)], fill=CREAM_D), d.line([letter[1], (CX - 1, BASE - 31)], fill=CREAM_D)
d.rectangle([CX + 2, BASE - 32, CX + 5, BASE - 29], fill=TEAL)
px(CX + 3, BASE - 31, PEACH), px(CX + 4, BASE - 30, PEACH)
for dx in range(-15, 16):                                     # the front of the slot, over the letter
    y = BASE - 36 + edge_at(dx)
    if img.getpixel((CX + dx, y)) != INK:
        px(CX + dx, y, INK)

# the plate with the collection times
d.rectangle([CX - 7, BASE - 20, CX + 6, BASE - 12], fill=CREAM, outline=INK)
for y, n in ((BASE - 18, 9), (BASE - 16, 7), (BASE - 14, 9)):
    d.line([(CX - 5, y), (CX - 5 + n, y)], fill=TEAL_D)

# the door at the foot, in the app's teal
dy = edge_at(0)
d.rectangle([CX - 6, BASE + dy - 20, CX + 6, BASE + dy], fill=TEAL, outline=INK)
d.line([(CX - 4, BASE + dy - 21), (CX + 4, BASE + dy - 21)], fill=INK)
d.line([(CX - 3, BASE + dy - 22), (CX + 3, BASE + dy - 22)], fill=INK)
d.line([(CX - 4, BASE + dy - 20), (CX + 4, BASE + dy - 20)], fill=TEAL), d.line([(CX - 3, BASE + dy - 21), (CX + 3, BASE + dy - 21)], fill=TEAL)
d.line([(CX, BASE + dy - 20), (CX, BASE + dy - 1)], fill=TEAL_D)
d.rectangle([CX - 4, BASE + dy - 17, CX - 2, BASE + dy - 11], fill=TEAL_L), d.rectangle([CX + 2, BASE + dy - 17, CX + 4, BASE + dy - 11], fill=TEAL_L)
d.line([(CX - 4, BASE + dy - 7), (CX + 4, BASE + dy - 7)], fill=PEACH)          # its own letter slot
px(CX + 2, BASE + dy - 4, WHITE)
d.rectangle([CX - 8, BASE + dy + 1, CX + 8, BASE + dy + 2], fill=STONE_L, outline=None)
d.line([(CX - 9, BASE + dy + 3), (CX + 9, BASE + dy + 3)], fill=STONE_D)
d.line([(CX - 9, BASE + dy + 1), (CX - 9, BASE + dy + 2)], fill=STONE_D), d.line([(CX + 9, BASE + dy + 1), (CX + 9, BASE + dy + 2)], fill=STONE_D)

# round windows either side, glowing
for wx, wy in ((CX - 16, BASE - 14), (CX + 16, BASE - 14)):
    d.ellipse([wx - 3, wy - 4, wx + 3, wy + 4], fill=GLOW, outline=INK)
    d.line([(wx, wy - 3), (wx, wy + 3)], fill=INK), d.line([(wx - 2, wy), (wx + 2, wy)], fill=INK)

# the cap: a teal rim wider than the body, and a low dome
CAP_RX, CAP_RY = RX + 4, RY + 2
for dx in range(-CAP_RX, CAP_RX + 1):
    drop = edge_at(dx, CAP_RX, CAP_RY)
    t = dx / CAP_RX
    colour = TEAL_L if -0.8 < t < -0.38 else TEAL if t < 0.34 else TEAL_D if t < 0.74 else TEAL_DD
    for k in range(5):
        px(CX + dx, TOP + drop - k, colour)
    px(CX + dx, TOP + drop + 1, INK)
    for s in range(1, 4):                                     # scallops along the rim
        if dx % 6 == 0:
            px(CX + dx, TOP + drop, TEAL_DD)
for k in range(0, 6):
    px(CX - CAP_RX - 1, TOP - k, INK), px(CX + CAP_RX + 1, TOP - k, INK)
DOME = 17
for dx in range(-CAP_RX, CAP_RX + 1):
    rise = int(round(DOME * (1 - (dx / CAP_RX) ** 2) ** 0.5))
    t = dx / CAP_RX
    colour = TEAL_L if -0.75 < t < -0.3 else TEAL if t < 0.4 else TEAL_D
    lip = edge_at(dx, CAP_RX, CAP_RY)
    for y in range(TOP - 5 - rise, TOP + lip - 4):
        px(CX + dx, y, colour)
    px(CX + dx, TOP - 6 - rise, INK)
    if abs(dx) == CAP_RX:
        px(CX + dx, TOP - 5, INK)
for dx in (-14, -5, 5, 14):                                   # ribs up the dome
    for k in range(2, DOME - 2):
        x = CX + int(dx * (1 - k / (DOME + 6)))
        y = TOP - 6 - k
        if img.getpixel((x, y)) in (TEAL, TEAL_L, TEAL_D):
            px(x, y, TEAL_DD if dx > 0 else TEAL_HI)
# the finial, the mast, and the paper plane perched on it
d.rectangle([CX - 2, TOP - DOME - 9, CX + 2, TOP - DOME - 6], fill=PEACH_D, outline=INK)
d.line([(CX, TOP - DOME - 10), (CX, TOP - DOME - 17)], fill=INK)
plane = [(CX - 8, TOP - DOME - 16), (CX + 9, TOP - DOME - 21), (CX - 3, TOP - DOME - 23)]
poly(plane, WHITE)
d.line([plane[0], plane[1]], fill=INK)
d.line([(CX - 2, TOP - DOME - 19), (CX + 8, TOP - DOME - 21)], fill=CREAM_D)
px(CX - 2, TOP - DOME - 15, INK), px(CX - 1, TOP - DOME - 14, INK)

# pigeons: one on the parcels, one on the dome
for bx, by, flip in ((30, 61, 1), (CX + 15, TOP - 16, -1)):
    for x, y, c in [(0, 0, STONE), (1, 0, STONE), (2, 0, STONE_L), (0, -1, STONE), (1, -1, STONE_L), (2, -2, STONE_L),
                    (3, -2, PEACH_DD), (-1, 0, STONE_D), (-2, 1, STONE_D), (1, 1, RED_D)]:
        px(bx + x * flip, by + y, c)

# ---- out front: mail sacks, and letters that missed the slot ------------------------------
def sack(x, y):
    d.ellipse([x, y - 6, x + 7, y], fill=SACK, outline=INK)
    d.line([(x + 2, y - 7), (x + 5, y - 7)], fill=INK)
    px(x + 3, y - 8, INK), px(x + 4, y - 8, INK)
    d.line([(x + 5, y - 4), (x + 5, y - 1)], fill=SACK_D)
    px(x + 2, y - 3, TEAL), px(x + 3, y - 3, TEAL)


sack(66, 112)
sack(72, 116)
sack(116, 110)
for x, y in ((60, 119), (84, 121)):
    poly([(x, y), (x + 5, y + 2), (x + 8, y), (x + 3, y - 2)], WHITE)
    px(x + 4, y, PEACH_DD)

# ---- the hanging sign, like the other open buildings have -------------------------------
sx, sy = 130, 76
d.rectangle([sx + 11, sy, sx + 12, sy + 34], fill=WOOD, outline=None)
d.line([(sx + 10, sy), (sx + 10, sy + 34)], fill=INK), d.line([(sx + 13, sy), (sx + 13, sy + 34)], fill=INK)
d.line([(sx + 10, sy + 35), (sx + 13, sy + 35)], fill=INK)
d.rectangle([sx, sy, sx + 13, sy + 1], fill=WOOD_D, outline=None)
d.line([(sx - 1, sy - 1), (sx + 13, sy - 1)], fill=INK), d.line([(sx - 1, sy + 2), (sx + 9, sy + 2)], fill=INK)
px(sx - 1, sy, INK), px(sx - 1, sy + 1, INK)
px(sx + 2, sy + 3, INK), px(sx + 7, sy + 3, INK)
d.rectangle([sx - 2, sy + 4, sx + 11, sy + 17], fill=CREAM, outline=INK)
d.rectangle([sx, sy + 6, sx + 9, sy + 15], fill=TEAL)
d.rectangle([sx + 1, sy + 8, sx + 8, sy + 13], fill=PEACH)
for x, y in [(1, 8), (2, 9), (3, 10), (4, 11), (5, 11), (6, 10), (7, 9), (8, 8)]:
    px(sx + x, sy + y, PEACH_DD)
px(sx + 4, sy + 12, TEAL), px(sx + 5, sy + 12, TEAL)

out = Path(__file__).resolve().parent.parent / 'static' / 'img' / 'village' / 'post-office.png'
img.save(out)
print(out, img.size, 'mast', (CX, TOP - DOME - 22))

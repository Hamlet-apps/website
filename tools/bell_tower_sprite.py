"""Draws the Bell Tower building for the village map (static/img/village/bell-tower.png).

A square watchtower seen corner-on: pale plaster walls on a stone foot, an orange band,
an open belfry with a brass bell in each arch, and a dark tented roof with a pennant. The map
rings the bell from BELL below (see `rings` in VillageMap.svelte). Needs Pillow.
Run:  python3 tools/bell_tower_sprite.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

W, H = 104, 138
INK = (44, 36, 48, 255)
WALL, WALL_SHADE, WALL_LINE, WALL_SHADE_LINE = (246, 240, 228, 255), (214, 204, 188, 255), (228, 219, 203, 255), (194, 183, 166, 255)
STONE, STONE_D, STONE_L = (170, 166, 158, 255), (126, 122, 118, 255), (206, 201, 193, 255)
ORANGE, ORANGE_D, ORANGE_DD, ORANGE_L = (242, 107, 29, 255), (200, 82, 20, 255), (160, 62, 16, 255), (255, 150, 84, 255)
SLATE, SLATE_D, SLATE_L, SLATE_HI = (52, 50, 62, 255), (36, 36, 42, 255), (78, 76, 92, 255), (108, 106, 124, 255)
BRASS, BRASS_D, BRASS_L = (236, 178, 70, 255), (190, 130, 44, 255), (255, 222, 140, 255)
DARK, DARK_L = (40, 30, 44, 255), (64, 50, 66, 255)
GLOW = (255, 214, 130, 255)
WOOD, WOOD_D = (122, 90, 60, 255), (92, 66, 46, 255)
CREAM = (255, 243, 222, 255)

# The near corner of the tower's foot, and half its width. Faces run back from the corner,
# two pixels across for every one up.
CX, BASE, HW = 30, 126, 20

# Where the bell hangs, in sprite pixels.
BELL = (CX, 44)

img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(img)


def px(x, y, colour):
    if 0 <= x < W and 0 <= y < H:
        img.putpixel((int(x), int(y)), colour)


def poly(points, fill, outline=INK):
    d.polygon(points, fill=fill, outline=outline)


def left(u, z, hw=HW):
    """A point on the left face: u back from the near corner, z above the ground."""
    return (CX - u, BASE - u // 2 - z)


def right(u, z):
    return (CX + u, BASE - u // 2 - z)


def storey(z0, z1, hw, fill_l, fill_r):
    """Two faces of a square block between heights z0 and z1."""
    poly([left(hw, z0), left(0, z0), left(0, z1), left(hw, z1)], fill_l)
    poly([right(0, z0), right(hw, z0), right(hw, z1), right(0, z1)], fill_r)


# ---- the stone pad it stands on, and a step down to the path --------------------------------
pad = [(CX - 28, BASE - 12), (CX, BASE + 2), (CX + 28, BASE - 12), (CX, BASE - 26)]
poly(pad, STONE_L, STONE_D)
poly([(CX - 28, BASE - 12), (CX, BASE + 2), (CX, BASE + 6), (CX - 28, BASE - 8)], STONE_D)
poly([(CX, BASE + 2), (CX + 28, BASE - 12), (CX + 28, BASE - 8), (CX, BASE + 6)], STONE)
for x, y in [(CX - 18, BASE - 10), (CX - 8, BASE - 5), (CX + 12, BASE - 6), (CX + 20, BASE - 11), (CX + 4, BASE - 1)]:
    px(x, y, STONE)

# ---- the foot: stone, a little wider than the shaft ----------------------------------------
storey(0, 8, HW + 2, STONE_D, STONE)
for u in range(2, HW + 2, 6):
    for z in (2, 3, 6):
        px(*left(u, z), (104, 100, 98, 255)), px(*right(u + 2, z), STONE_L)

# ---- the shaft --------------------------------------------------------------------------------
SHAFT = 62
storey(8, SHAFT, HW, WALL_SHADE, WALL)
for z in range(13, SHAFT, 5):                                 # courses, a touch darker
    for u in range(1, HW):
        if (u + z) % 9:
            px(*left(u, z), WALL_SHADE_LINE), px(*right(u, z), WALL_LINE)

# the door, on the lit face, in the app's orange
for u in range(6, 15):
    top = 23 if u in (6, 14) else 25 if u in (7, 13) else 26
    for z in range(8, top + 1):
        edge = u in (6, 14) or z == top
        px(*right(u, z), INK if edge else ORANGE_D if u == 10 else ORANGE)
px(*right(12, 16), BRASS_L)
for u in range(8, 13):
    px(*right(u, 22), ORANGE_L)

# narrow windows, glowing: one over the door, two up the shaded face
for face, u0, z0 in ((right, 9, 36), (left, 9, 20), (left, 9, 40)):
    for u in range(u0, u0 + 4):
        for z in range(z0, z0 + 10):
            edge = u in (u0, u0 + 3) or z in (z0, z0 + 9)
            px(*face(u, z), INK if edge else GLOW)
    px(*face(u0 + 1, z0 + 9), INK), px(*face(u0 + 2, z0 + 10), INK), px(*face(u0 + 1, z0 + 10), INK)

# a notice board by the door: the day's list
bx, by = right(17, 22)
d.rectangle([bx - 1, by - 2, bx + 2, by + 8], fill=CREAM, outline=INK)
px(bx, by + 1, ORANGE), px(bx + 1, by + 3, WALL_SHADE_LINE), px(bx, by + 5, WALL_SHADE_LINE)

# ---- the orange band under the belfry --------------------------------------------------------
storey(SHAFT, SHAFT + 6, HW + 2, ORANGE_D, ORANGE)
for u in range(1, HW + 2):
    px(*left(u, SHAFT + 5), ORANGE), px(*right(u, SHAFT + 5), ORANGE_L)
    if u % 4 == 0:
        px(*left(u, SHAFT + 2), ORANGE_DD), px(*right(u, SHAFT + 2), ORANGE_D)

# ---- the belfry: open on every side, with the bell inside -----------------------------------
B0, B1 = SHAFT + 6, SHAFT + 30
storey(B0, B1, HW, DARK, DARK_L)                             # the dark inside, seen through the arches
# daylight through the far arches
for face in (left, right):
    for u in range(5, 16):
        rise = 16 - (abs(u - 10) ** 2) // 5
        for z in range(B0 + 3, B0 + rise):
            px(*face(u, z), (120, 170, 196, 255) if face is right else (98, 146, 172, 255))

# a bell in each arch; they hang from one beam, so they swing together
def bell(cx, top):
    d.line([(cx, top - 3), (cx, top)], fill=WOOD_D)
    for row, half in enumerate([1, 2, 2, 3, 3, 3, 4, 5]):
        y = top + row
        for x in range(cx - half, cx + half + 1):
            t = (x - cx) / half
            px(x, y, BRASS_L if -0.8 < t < -0.2 else BRASS if t < 0.45 else BRASS_D)
        px(cx - half - 1, y, INK), px(cx + half + 1, y, INK)
    d.line([(cx - 1, top - 1), (cx + 1, top - 1)], fill=INK)
    d.line([(cx - 5, top + 8), (cx + 5, top + 8)], fill=INK)
    px(cx, top + 9, BRASS_D), px(cx, top + 10, INK), px(cx - 1, top + 9, INK), px(cx + 1, top + 9, INK)


for face in (left, right):
    x, y = face(10, B1 - 9)
    bell(x, y)

# posts at the corners and arches between them, in plaster
for face, base_c, shade_c in ((left, WALL_SHADE, WALL_SHADE_LINE), (right, WALL, WALL_LINE)):
    for z in range(B0, B1 + 1):
        for u in (0, 1, 2, 3, HW - 3, HW - 2, HW - 1, HW):
            px(*face(u, z), INK if u in (3, HW - 3) and z < B1 - 5 else base_c)
    for u in range(3, HW - 2):                                # the arch: a flat head with rounded shoulders
        drop = 6 if u in (4, HW - 4) else 5 if u in (5, HW - 5) else 4
        if u in (3, HW - 3):
            drop = 8
        for z in range(B1 - drop, B1 + 1):
            px(*face(u, z), base_c)
        px(*face(u, B1 - drop), INK)
    for u in range(0, HW + 1):                                # a sill along the bottom
        px(*face(u, B0), shade_c), px(*face(u, B0 + 1), base_c), px(*face(u, B0 + 2), INK)
for z in range(B0, B1 + 1):                                   # outlines
    px(*left(HW, z), INK), px(*right(HW, z), INK), px(*left(0, z), INK)

# ---- the roof: tented, overhanging, dark slate with an orange edge --------------------------
OVER, APEX = HW + 5, (CX, 4)
eave_l, eave_c, eave_r = left(OVER, B1 - 2), (CX, BASE - B1 + 3), right(OVER, B1 - 2)
poly([eave_l, eave_c, APEX], SLATE_D)
poly([eave_c, eave_r, APEX], SLATE)
for k in range(1, 9):                                         # rows of slates
    t = k / 9
    for face_l, face_r, colour in ((eave_l, eave_c, SLATE), (eave_c, eave_r, SLATE_L)):
        a = (face_l[0] + (APEX[0] - face_l[0]) * t, face_l[1] + (APEX[1] - face_l[1]) * t)
        b = (face_r[0] + (APEX[0] - face_r[0]) * t, face_r[1] + (APEX[1] - face_r[1]) * t)
        n = int(abs(b[0] - a[0]))
        for i in range(1, n):
            if (i + k) % 3:
                px(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, colour)
d.line([eave_c, APEX], fill=SLATE_HI)
d.line([(eave_l[0], eave_l[1] + 1), (eave_c[0], eave_c[1] + 1)], fill=ORANGE_D)
d.line([(eave_c[0], eave_c[1] + 1), (eave_r[0], eave_r[1] + 1)], fill=ORANGE)
d.line([(eave_l[0], eave_l[1] + 2), (eave_c[0], eave_c[1] + 2)], fill=INK)
d.line([(eave_c[0], eave_c[1] + 2), (eave_r[0], eave_r[1] + 2)], fill=INK)
px(eave_l[0], eave_l[1] + 1, INK), px(eave_r[0], eave_r[1] + 1, INK)

# the finial and a pennant
d.line([(CX, 0), (CX, 5)], fill=INK)
d.rectangle([CX - 1, 4, CX + 1, 6], fill=BRASS, outline=INK)
poly([(CX + 1, 0), (CX + 8, 1), (CX + 1, 3)], ORANGE)

# ---- the hanging sign, the size the Town Hall's and the Pavilion's are --------------------
PX, SY = 97, 72                                               # the post, and the top of its arm
d.rectangle([PX, SY, PX + 2, SY + 50], fill=WOOD, outline=None)
d.line([(PX - 1, SY), (PX - 1, SY + 50)], fill=INK), d.line([(PX + 3, SY), (PX + 3, SY + 50)], fill=INK)
d.line([(PX - 1, SY + 51), (PX + 3, SY + 51)], fill=INK)
d.line([(PX + 2, SY + 1), (PX + 2, SY + 50)], fill=WOOD_D)
d.rectangle([PX - 32, SY, PX + 3, SY + 2], fill=WOOD, outline=None)       # the arm
d.line([(PX - 33, SY - 1), (PX + 3, SY - 1)], fill=INK), d.line([(PX - 33, SY + 3), (PX - 1, SY + 3)], fill=INK)
d.line([(PX - 33, SY), (PX - 33, SY + 2)], fill=INK)
d.line([(PX - 32, SY + 2), (PX - 1, SY + 2)], fill=WOOD_D)
for k in range(1, 8):                                          # a brace in the corner
    px(PX - 1 - k, SY + 3 + 8 - k, WOOD_D), px(PX - 2 - k, SY + 3 + 8 - k, INK)
for x in (PX - 27, PX - 10):                                   # two links of chain
    px(x, SY + 4, INK), px(x, SY + 5, INK)

# the board: the app's orange tile with its tower, redrawn small
BX, BY, BS = PX - 31, SY + 6, 26
d.rounded_rectangle([BX, BY, BX + BS - 1, BY + BS - 1], radius=5, fill=ORANGE, outline=INK)
d.line([(BX + 5, BY + 1), (BX + BS - 6, BY + 1)], fill=ORANGE_L)
d.line([(BX + 5, BY + BS - 2), (BX + BS - 6, BY + BS - 2)], fill=ORANGE_D)
LOGO = [
    '........XX........',
    '.......XXXX.......',
    '......XXXXXX......',
    '.....XXXXXXXX.....',
    '....XXXXXXXXXX....',
    '...XXXXXXXXXXXX...',
    '....XXXXXXXXXX....',
    '....XXX....XXX....',
    '....XX......XX....',
    '....XX..XX..XX....',
    '....XX.XXXX.XX....',
    '....XX.XXXX.XX....',
    '....XX.XXXX.XX....',
    '....XX..XX..XX....',
    '....XX......XX....',
    '....XX......XX....',
    '...XXXXXXXXXXXX...',
    '...XXXXXXXXXXXX...',
]
for y, row in enumerate(LOGO):
    for x, ch in enumerate(row):
        if ch == 'X':
            px(BX + 4 + x, BY + 4 + y, SLATE_D)

out = Path(__file__).resolve().parent.parent / 'static' / 'img' / 'village' / 'bell-tower.png'
img.save(out)
print(out, img.size, 'bell', BELL)

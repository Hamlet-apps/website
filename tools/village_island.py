"""Grows the village island and redraws the map's ground layers.

The island was drawn once as a single picture (tools/art/island-base.png, with the things
that stand in front of buildings in tools/art/overlay-base.png). This adds Harbour Point,
the headland south-east of the dock where the Post Office stands, in the same style:
grass, a sandy rim, the brown bank and two rings of shallow water. Pixels whose place on
the coast did not change are kept exactly as drawn.

Writes static/img/village/island.png and overlay.png. Then run tools/village_scene.py.
Needs Pillow and numpy.  Run:  python3 tools/village_island.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / 'tools' / 'art'
OUT = ROOT / 'static' / 'img' / 'village'

# The map grew downwards only, so everything already placed keeps its coordinates.
W, H = 960, 720
rng = np.random.default_rng(7)


def rgb(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


GRASS, GRASS_LIGHT, GRASS_DIM = rgb('7db454'), rgb('87bd5a'), rgb('74ac50')
BLADE_DARK, BLADE_LIGHT, SHADE = rgb('68a04a'), rgb('94c866'), rgb('669344')
SAND, SAND_DARK = rgb('e8d6a0'), rgb('d6c288')
BANK_TOP, BANK, BANK_SPECK, BANK_FOOT = rgb('c6b078'), rgb('967450'), rgb('846444'), rgb('6c523a')
FOAM, WATER_NEAR, WATER_FAR = rgb('e4f5f3'), rgb('5cb2cc'), rgb('48a0c0')
DIRT, DIRT_DARK, DIRT_LIGHT = rgb('ceaa72'), rgb('ba9460'), rgb('debe88')
BANK_COLOURS = {BANK_TOP, BANK, BANK_SPECK, BANK_FOOT}
SEA_COLOURS = {FOAM, WATER_NEAR, WATER_FAR}
COAST_COLOURS = BANK_COLOURS | SEA_COLOURS | {SAND, SAND_DARK}

BANK_HEIGHT = 8          # the bank below the grass, in pixels
SAND_WIDTH = 8
NEAR_WIDTH, FAR_WIDTH = 10, 20
REACH = 22

# ---- the old island ---------------------------------------------------------------------
base_img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
base_img.alpha_composite(Image.open(ART / 'island-base.png').convert('RGBA'))
base = np.array(base_img)


def is_colour(arr, colours):
    out = np.zeros(arr.shape[:2], bool)
    for c in colours:
        out |= (arr[:, :, 0] == c[0]) & (arr[:, :, 1] == c[1]) & (arr[:, :, 2] == c[2]) & (arr[:, :, 3] == 255)
    return out


# Sea = everything reachable from the corner through empty or water-coloured pixels (the
# pond is water-coloured too, but shut in by land).
passable = (base[:, :, 3] == 0) | is_colour(base, SEA_COLOURS)
flood = Image.fromarray(np.where(passable, 0, 255).astype(np.uint8)).copy()
ImageDraw.floodfill(flood, (0, 0), 128)
old_land = np.array(flood) != 128

# The bank is the brown strip at the foot of the land; what is left is the top surface.
bank_coloured = is_colour(base, BANK_COLOURS) & old_land
old_top = old_land.copy()
below_is_sea = np.zeros((H, W), bool)
below_is_sea[:-1] = ~old_land[1:]
edge = old_land & below_is_sea
for _ in range(BANK_HEIGHT + 2):
    strip = edge & bank_coloured
    old_top &= ~strip
    edge = np.zeros((H, W), bool)
    edge[:-1] = strip[1:]
    edge &= old_land

# ---- the new headland -------------------------------------------------------------------
yy, xx = np.mgrid[0:H, 0:W].astype(float)


def blob(cx, cy, rx, ry, wobble):
    angle = np.arctan2((yy - cy) / ry, (xx - cx) / rx)
    r = np.hypot((xx - cx) / rx, (yy - cy) / ry)
    edge = 1 + sum(a * np.sin(k * angle + p) for a, k, p in wobble)
    return r < edge


headland = (
    blob(716, 556, 172, 84, [(0.05, 3, 1.0), (0.035, 5, 2.4), (0.02, 9, 0.3)])
    | blob(806, 590, 84, 50, [(0.06, 3, 2.0), (0.03, 7, 1.1)])
    | blob(606, 522, 76, 36, [(0.04, 4, 0.6)])
    | blob(782, 474, 96, 52, [(0.04, 5, 1.7)])
)
new_top = old_top | headland


def distance_to(mask, reach=REACH):
    """Distance from every pixel to the nearest pixel of `mask`, up to `reach`."""
    out = np.full(mask.shape, np.inf)
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            d = (dx * dx + dy * dy) ** 0.5
            if d > reach:
                continue
            shifted = np.zeros_like(mask)
            ys, yd = (slice(0, H - dy), slice(dy, H)) if dy >= 0 else (slice(-dy, H), slice(0, H + dy))
            xs, xd = (slice(0, W - dx), slice(dx, W)) if dx >= 0 else (slice(-dx, W), slice(0, W + dx))
            shifted[yd, xd] = mask[ys, xs]
            out = np.where(shifted & (d < out), d, out)
    return out


def coast(top):
    """Each pixel's place on the coast: depth below the grass, distance in from the edge
    and distance out to sea."""
    depth = np.zeros((H, W), int)             # 1..BANK_HEIGHT on the bank
    for k in range(1, BANK_HEIGHT + 1):
        shifted = np.zeros_like(top)
        shifted[k:] = top[:-k]
        depth = np.where((depth == 0) & shifted & ~top, k, depth)
    land = top | (depth > 0)
    inland = distance_to(~top)                # for pixels of the top surface
    offshore = distance_to(land)              # for pixels of the sea
    kind = np.zeros((H, W), int)              # 0 empty, 1 far water, 2 near water, 3 foam,
    kind[offshore <= FAR_WIDTH] = 1           # 4 bank, 5 sand, 6 inland
    kind[offshore <= NEAR_WIDTH] = 2
    kind[offshore <= 2.2] = 3
    kind[depth > 0] = 4
    kind[top] = 6
    kind[top & (inland <= SAND_WIDTH)] = 5
    return kind, depth, inland, offshore


old_kind, _, old_inland, _ = coast(old_top)
kind, depth, inland, offshore = coast(new_top)


def smooth_noise(cell):
    small = rng.random((H // cell + 2, W // cell + 2))
    big = Image.fromarray((small * 255).astype(np.uint8)).resize((W + cell, H + cell), Image.BICUBIC)
    return np.array(big)[:H, :W] / 255


speck = rng.random((H, W))
patches = smooth_noise(26)
ragged = smooth_noise(9) * 4 - 2 + (rng.random((H, W)) - 0.5) * 1.6

paint = np.zeros((H, W, 4), np.uint8)


def put(mask, colour):
    paint[mask] = colour


# grass: three tones in soft patches, with single blades lighter and darker
put(np.ones((H, W), bool), GRASS)
put(patches > 0.66, GRASS_LIGHT)
put(patches < 0.34, GRASS_DIM)
put(speck < 0.022, BLADE_DARK)
put(speck > 0.978, BLADE_LIGHT)
grass = paint.copy()
# sand, with a ragged inner edge
sand = new_top & (inland <= SAND_WIDTH + ragged)
put(sand, SAND)
put(sand & (speck < 0.07), SAND_DARK)
put(sand & (inland <= 1.5) & (speck > 0.5), SAND_DARK)
# bank
put(depth >= 1, BANK_TOP)
put(depth >= 3, BANK)
put((depth >= 3) & (depth <= 6) & (speck < 0.08), BANK_SPECK)
put(depth >= 7, BANK_FOOT)
# sea
put(kind == 1, WATER_FAR)
put(kind == 2, WATER_NEAR)
put((kind == 2) & (speck > 0.985), FOAM)
put((kind == 3) & ((offshore <= 1.2) | (speck < 0.45)), FOAM)
put((kind == 3) & ~((offshore <= 1.2) | (speck < 0.45)), WATER_NEAR)
put(kind == 0, (0, 0, 0, 0))

# Keep the drawn island wherever a pixel's place on the coast is what it was; repaint
# where it changed, and old shore that is now inland.
changed = kind != old_kind
stale = (kind == 6) & is_colour(base, COAST_COLOURS) & (old_inland <= 16) & (inland > 16)
changed |= stale
island = np.where(changed[:, :, None], paint, base)

# ---- things on the headland -------------------------------------------------------------
img = Image.fromarray(island.astype(np.uint8)).copy()
px = img.load()


GROUND = {c[:3] for c in (GRASS, GRASS_LIGHT, GRASS_DIM, BLADE_DARK, BLADE_LIGHT, SHADE, DIRT, DIRT_DARK, DIRT_LIGHT)}
GROUND |= {rgb('649043')[:3], rgb('609848')[:3], rgb('be9864')[:3], rgb('aa8658')[:3]}


def on_grass(x, y):
    return 0 <= x < W and 0 <= y < H and kind[y, x] == 6 and inland[y, x] > SAND_WIDTH + 3


def path(points, half):
    """A dirt path through `points`, `half` pixels to each side, ragged at the edges."""
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        length = max(abs(x2 - x1), abs(y2 - y1))
        for i in range(length + 1):
            cx = x1 + (x2 - x1) * i / length
            cy = y1 + (y2 - y1) * i / length
            for dy in range(-half - 1, half + 2):
                for dx in range(-half * 2 - 2, half * 2 + 3):
                    x, y = int(round(cx + dx)), int(round(cy + dy))
                    if not (0 <= x < W and 0 <= y < H) or kind[y, x] != 6 or px[x, y][:3] in STANDING:
                        continue
                    # paths are seen from above at an angle: twice as wide as they are deep
                    d = ((dx / 2) ** 2 + dy ** 2) ** 0.5
                    if d <= half + ragged[y, x] * 0.5:
                        s = speck[y, x]
                        px[x, y] = DIRT_DARK if s < 0.07 else DIRT_LIGHT if s > 0.96 else DIRT


def flowers(cx, cy, rx, ry, colours, count):
    for _ in range(count):
        x = int(cx + rng.normal() * rx)
        y = int(cy + rng.normal() * ry)
        if on_grass(x, y) and px[x, y][:3] in (GRASS[:3], GRASS_LIGHT[:3], GRASS_DIM[:3], BLADE_DARK[:3], BLADE_LIGHT[:3]):
            px[x, y] = colours[int(rng.integers(len(colours)))]


def shadow(cx, cy, rx, ry):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 and 0 <= x < W and 0 <= y < H:
                if px[x, y][:3] in (GRASS[:3], GRASS_LIGHT[:3], GRASS_DIM[:3], BLADE_DARK[:3], BLADE_LIGHT[:3]):
                    px[x, y] = SHADE


TREE = Image.open(ART / 'tree.png').convert('RGBA')
PINE = Image.open(ART / 'pine.png').convert('RGBA')
PINK = {  # the round tree's greens, turned into blossom
    (112, 180, 100): rgb('f8c4da'), (74, 146, 84): rgb('ea9cc0'), (48, 108, 74): rgb('d07ca6'),
    (36, 70, 50): rgb('a45c84'),
}


def blossom(sprite):
    out = sprite.copy()
    p = out.load()
    for y in range(out.height):
        for x in range(out.width):
            if p[x, y][3] and p[x, y][:3] in PINK:
                p[x, y] = PINK[p[x, y][:3]]
    return out


def plant(layer, sprite, foot_x, foot_y):
    """Stand a tree with the foot of its trunk at (foot_x, foot_y)."""
    if layer is img:
        shadow(foot_x + 5, foot_y - 1, 9, 3)
    layer.alpha_composite(sprite, (foot_x - sprite.width // 2, foot_y - sprite.height + 1))


STANDING = {c[:3] for sprite in (TREE, PINE) for c in sprite.get_flattened_data() if c[3]}
STANDING |= {c[:3] for c in base_img.crop((536, 416, 561, 443)).get_flattened_data()} - GROUND   # the blossom tree by the turn

def unpave(start, end, reach, until_x):
    """Turn a stretch of path back into grass."""
    (x1, y1), (x2, y2) = start, end
    dirt = {c[:3] for c in (DIRT, DIRT_DARK, DIRT_LIGHT)} | {rgb('be9864')[:3], rgb('aa8658')[:3]}
    for y in range(min(y1, y2) - reach, max(y1, y2) + reach + 1):
        for x in range(min(x1, x2) - reach, min(max(x1, x2) + reach, until_x) + 1):
            t = max(0, min(1, ((x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)) / ((x2 - x1) ** 2 + (y2 - y1) ** 2)))
            if ((x - x1 - t * (x2 - x1)) ** 2 + (y - y1 - t * (y2 - y1)) ** 2) ** 0.5 <= reach and px[x, y][:3] in dirt:
                px[x, y] = tuple(int(v) for v in grass[y, x])


# The Gatehouse is the way into the village, so no path may leave the dock road below it.
# The Switchboard's old path did (it was a cottage's, from before the gate): take it up and
# lay one from its door to the road just inside the gate instead.
unpave((394, 432), (458, 466), 8, 461)
path([(404, 419), (470, 386)], 3)

# The post road. It leaves the path that runs from the Gatehouse to the Bank's plot, so
# it too starts inside the gate, and ends at the Post Office's forecourt.
path([(556, 430), (633, 468), (700, 502), (750, 527)], 5)
path([(712, 498), (776, 530)], 9)        # the forecourt

flowers(640, 560, 16, 6, [rgb('f6f6ee'), rgb('f0d050'), rgb('f6f6ee')], 30)
flowers(760, 628, 16, 5, [rgb('e24848'), rgb('f4b8d0'), rgb('e24848')], 30)
flowers(850, 590, 10, 6, [rgb('f0d050'), rgb('f6f6ee'), rgb('9c7ad0')], 22)
flowers(716, 560, 150, 60, [rgb('f6f6ee'), rgb('f0d050'), rgb('f4b8d0'), rgb('e24848')], 60)

# Trees behind and beside the Post Office go on the island; trees in front of it go on
# the overlay, which is drawn over the buildings.
BEHIND = [
    (TREE, 836, 520), (PINE, 856, 532), (TREE, 872, 548), (blossom(TREE), 880, 580),
    (PINE, 600, 588), (TREE, 618, 600), (TREE, 850, 612), (PINE, 828, 624),
    (blossom(TREE), 668, 622), (TREE, 574, 540), (blossom(TREE), 592, 556), (PINE, 700, 612),
]
for sprite, x, y in sorted(BEHIND, key=lambda t: t[2]):
    plant(img, sprite, x, y)

overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
overlay.alpha_composite(Image.open(ART / 'overlay-base.png').convert('RGBA'))

img.save(OUT / 'island.png')
overlay.save(OUT / 'overlay.png')
print('island', img.size, 'changed pixels', int(changed.sum()))

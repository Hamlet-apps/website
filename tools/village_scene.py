"""Puts the village together as one still picture (static/img/village/scene.png), for the
scrolling home page: the island, the ship, every building, and what stands in front.

Placements are the map's (VillageMap.svelte), in art pixels: map pixels divided by 3.
Needs Pillow.  Run after the other tools:  python3 tools/village_scene.py
"""
from pathlib import Path

from PIL import Image

ART = Path(__file__).resolve().parent.parent / 'static' / 'img' / 'village'

# Back to front, as on the map.
BUILDINGS = [
    ('bell-tower', 455, 125),
    ('town-hall', 288, 141),
    ('pavilion', 504, 125),
    ('bank', 547, 325),
    ('switchboard', 346, 322),
    ('gatehouse', 436, 394),
    ('post-office', 686, 398),
]


def load(name):
    return Image.open(ART / f'{name}.png').convert('RGBA')


scene = load('island')
scene.alpha_composite(load('ship'), (457, 499))
for name, x, y in BUILDINGS:
    scene.alpha_composite(load(name), (x, y))
scene.alpha_composite(load('overlay'))
scene.alpha_composite(load('windmill').crop((0, 0, 45, 50)), (681, 253))
scene.save(ART / 'scene.png')
print(ART / 'scene.png', scene.size)

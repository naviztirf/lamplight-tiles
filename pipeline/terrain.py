"""New terrain tiles (custom-tiles/terrain/<FEAT>.png, 128x128, fully opaque).

Each feature gets four lighting versions, made here rather than drawn, in
their own row of the sheet (TERRAIN_ROW).  "Treatment B", picked on
2026-11-16: the player's own light is warm, the rest of what's in view is
neutral, remembered lit rooms a little faded, and remembered dark areas dim,
cool and washed out.
"""
from pathlib import Path

from PIL import Image, ImageEnhance

import tileset_map

DIR = Path(__file__).resolve().parent / "terrain"
TERRAIN_ROW = tileset_map.EXTRA_ROW + 1
LIGHTS = ("torch", "los", "lit", "dark")
WALLS = {"GRANITE", "PERM", "MAGMA", "QUARTZ", "MAGMA_K", "QUARTZ_K"}


def _shade(im, k, rgb=(1, 1, 1), sat=1.0):
    im = ImageEnhance.Brightness(im).enhance(k)
    if sat != 1:
        im = ImageEnhance.Color(im).enhance(sat)
    return Image.merge("RGB", [ch.point(lambda v, m=m: min(255, int(v * m)))
                               for ch, m in zip(im.split(), rgb)])


def lit_version(im, light, wall):
    if light == "torch":
        return _shade(im, 1.0, (1.08, 1.0, 0.88))
    if light == "los":
        return _shade(im, 0.72)
    if light == "lit":
        return _shade(im, 0.62, (0.97, 0.99, 1.03), sat=0.8)
    return _shade(im, 0.42 if wall else 0.55, (0.92, 0.97, 1.10), sat=0.5)


def features():
    """{FEAT: base image} for every terrain tile that has been made."""
    return {p.stem: Image.open(p).convert("RGB").resize((128, 128), Image.LANCZOS)
            for p in sorted(DIR.glob("*.png"))}


def place(sheet, tile=128):
    """Paste every lighting version into TERRAIN_ROW; returns prf lines."""
    lines = ["", "##### New terrain (written by custom-tiles/build_128.py) #####"]
    col = 0
    for feat, im in features().items():
        for light in LIGHTS:
            sheet.paste(lit_version(im, light, feat in WALLS).convert("RGBA"),
                        (col * tile, TERRAIN_ROW * tile))
            lines.append(f"feat:{feat}:{light}:0x{0x80 + TERRAIN_ROW:02X}:0x{0x80 + col:02X}")
            col += 1
    return lines

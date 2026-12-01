"""Spell-effect tiles: the picked ball and bolt for each element (gf.csv).

The ball is the "static" picture (an explosion, or a bolt that isn't
moving one square at a time); the bolt was drawn flying left to right and is
rotated here for the other three directions the game asks for:
  90 = horizontal, 0 = vertical, 45 = "/" diagonal, 135 = "\\" diagonal.
Effects are drawn over the map with their own transparency, so they need no
lighting versions. They sit in their own rows below the traps.
"""
import csv
from pathlib import Path

from PIL import Image

import traps

WORK = Path(__file__).resolve().parent
CANDIDATES = WORK / "candidates"
GF_ROW = traps.TRAP_ROW + traps.ROWS
ROWS = 2                  # 26 effects x 5 pictures = 130 cells > 128 a row
BALL = 112
BOLT = 122
# Weaker versions of an element (the Phial, Call Light) use the same pictures
WEAK = {"LIGHT": ["LIGHT_WEAK"], "DARK": ["DARK_WEAK"]}


def _fit(im, size):
    k = size / max(im.size)
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)


def _centred(im):
    tile = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    tile.alpha_composite(im, ((128 - im.width) // 2, (128 - im.height) // 2))
    return tile


def _picked(slug):
    folder = CANDIDATES / slug
    marker = folder / "PICKED"
    if not marker.exists():
        return None
    im = Image.open(folder / "cut" / Path(marker.read_text().strip()).name).convert("RGBA")
    return im.crop(im.getbbox()) if im.getbbox() else im


def pictures(code):
    """{direction: tile} for one element's picked art (only what's picked)."""
    out = {}
    ball = _picked(f"gf-{code.lower()}-ball")
    if ball:
        out["static"] = _centred(_fit(ball, BALL))
    bolt = _picked(f"gf-{code.lower()}-bolt")
    if bolt:
        for direction, angle in (("90", 0), ("0", 90), ("45", 45), ("135", -45)):
            turned = bolt.rotate(angle, resample=Image.BICUBIC, expand=True)
            turned = turned.crop(turned.getbbox())
            out[direction] = _centred(_fit(turned, BOLT))
    return out


def place(sheet, tile=128):
    """Paste every picked effect into GF_ROW; returns prf lines. The default
    ("*") comes first so the elements listed after it override it."""
    lines = ["", "##### New spell effects (written by custom-tiles/build_128.py) #####"]
    n = 0
    for g in csv.DictReader((WORK / "gf.csv").open(encoding="utf-8")):
        name = "*" if g["code"] == "DEFAULT" else g["code"]
        for direction, im in pictures(g["code"]).items():
            row, col = GF_ROW + n // 128, n % 128
            assert row < GF_ROW + ROWS
            sheet.paste(im, (col * tile, row * tile))
            for alias in [name] + WEAK.get(name, []):
                lines.append(f"GF:{alias}:{direction}:0x{0x80 + row:02X}:0x{0x80 + col:02X}")
            n += 1
    return lines

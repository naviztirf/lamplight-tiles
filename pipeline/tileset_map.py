"""Where each monster and player tile sits in the Shockbolt sheet.

Shared by build_128.py and review.py. Positions are (column, row) in tile
units; slugs match prompts.csv.

Shockbolt has masculine and feminine player art. Androgynous player tiles
are our addition: each race/class gets a cell in EXTRA_ROW, the first row
past Shockbolt's art, and build_128.py writes the pref lines that use it.
"""
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHOCKBOLT = ROOT / "lib" / "tiles" / "shockbolt"
TALL_ROWS = range(27, 32)   # Shockbolt's "extra:1:27:31"
EXTRA_ROW = 32

ENTRY = re.compile(r"^monster:(.+?):0x([0-9A-Fa-f]{2}):0x([0-9A-Fa-f]{2})")


def slug(name):
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")


def _pos(m):
    return int(m.group(3), 16) - 0x80, int(m.group(2), 16) - 0x80


def monster_positions():
    """slug -> (column, row) for every monster."""
    pos = {}
    text = (SHOCKBOLT / "graf-shb-dark.prf").read_text(encoding="utf-8")
    for line in text.splitlines():
        m = ENTRY.match(line)
        if m and not m.group(1).startswith("<"):
            pos.setdefault(slug(m.group(1)), _pos(m))
    return pos


def player_tiles():
    """Every player tile, in Shockbolt's order, as dicts with race, cls,
    look ('male', 'female' or 'androgynous'), slug and pos."""
    tiles, race, cond = [], None, ""
    text = (SHOCKBOLT / "xtra-shb.prf").read_text(encoding="utf-8")
    for line in text.splitlines():
        header = re.match(r"^#####\s+(.+?)\s+Classes\s+#####", line)
        if header:
            race = header.group(1)
        elif line.startswith("?:"):
            cond = line
        elif race and line.startswith("monster:<player>"):
            cls = re.search(r"\$CLASS (\w+)", cond)
            cls = cls.group(1) if cls else "Warrior"
            look = "female" if "$GENDER Female" in cond else "male"
            tiles.append({"race": race, "cls": cls, "look": look,
                          "slug": slug(f"player {race} {cls} {look}"),
                          "pos": _pos(ENTRY.match(line))})

    masculine = [t for t in tiles if t["look"] == "male"]
    for n, t in enumerate(masculine):
        tiles.append({**t, "look": "androgynous",
                      "slug": slug(f"player {t['race']} {t['cls']} androgynous"),
                      "pos": (n, EXTRA_ROW), "fallback": t["pos"]})
    return tiles


def player_positions():
    """slug -> (column, row) for every player tile."""
    return {t["slug"]: t["pos"] for t in player_tiles()}


def all_positions():
    from items import item_positions
    return {**monster_positions(), **player_positions(), **item_positions()}

"""Build Lamplight, the stand-alone tileset, at lib/tiles/lamplight.

Usage: custom-tiles/.venv/bin/python custom-tiles/build_lamplight.py
       (run build_128.py first; it records which cells hold our own art)

build_128.py paints our art over Shockbolt's sheet, because that is how the
set grew. This script takes only our own cells from that sheet, packs them
into a fresh, compact sheet of our own layout, and writes one pref file
(graf-lamplight.prf) for it. Nothing of Shockbolt's art is copied: a pref
line whose cell doesn't hold our art is dropped and reported, so whatever
isn't finished shows as the game's plain text character instead.

Finally it checks the result against the game data (monsters, objects,
flavours, terrain, traps and spell effects) and lists anything without a
tile, in custom-tiles/lamplight-coverage.txt.
"""
import json
import re
from collections import OrderedDict
from pathlib import Path

from PIL import Image

import tileset_map

Image.MAX_IMAGE_PIXELS = None

ROOT = tileset_map.ROOT
WORK = ROOT / "custom-tiles"
SRC = ROOT / "lib" / "tiles" / "custom128"
DST = ROOT / "lib" / "tiles" / "lamplight"
GAMEDATA = ROOT / "lib" / "gamedata"
LIST = ROOT / "lib" / "tiles" / "list.txt"

NAME = "Lamplight"
SERIAL = 10
SHEET = "lamplight-128.png"
PREF = "graf-lamplight.prf"
TILE = 128
COLS = 64            # 8192 px wide; the game allows up to 128 columns and rows
LIGHTS = ("torch", "los", "lit", "dark")

# Plain Angband stops reading a pref file at the first item type it doesn't
# know, and it has no bags. A line skipped by a condition isn't checked, and
# only the modified game has $APPEARANCE, so one file works in both.
MOD_ONLY = ("[IOR [EQU $APPEARANCE Masculine] [EQU $APPEARANCE Feminine] "
            "[EQU $APPEARANCE Non-binary] ]")

LINE = re.compile(r"^(.*?):0x([0-9A-Fa-f]{2}):0x([0-9A-Fa-f]{2})(?:\s+#.*)?\s*$")


def read_prf(path, cond="1"):
    """(condition, fields, (col, row)) for every tile line, with %: includes
    expanded in place. An included file starts and ends with no condition,
    as it does in the game."""
    out = []
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("?:"):
            cond = line[2:].strip()
        elif line.startswith("%:"):
            out += read_prf(path.parent / line[2:].strip())
        else:
            m = LINE.match(line)
            if m and int(m.group(2), 16) >= 0x80:
                out.append((cond, m.group(1).split(":"),
                            (int(m.group(3), 16) - 0x80, int(m.group(2), 16) - 0x80)))
    return out


def modern(cond):
    """Shockbolt's feminine tiles key on $GENDER; this game calls it
    appearance."""
    return cond.replace("[EQU $GENDER Female]", "[EQU $APPEARANCE Feminine]")


def entries():
    """Every tile line in the order the game reads them, GF lines split into
    one per element (Shockbolt groups several elements on one line)."""
    out = []
    for cond, fields, cell in read_prf(SRC / "graf-shb-dark.prf"):
        if fields[0] == "GF":
            for name in fields[1].split("|"):
                out.append((modern(cond), ["GF", name.strip(), *fields[2:]], cell))
        else:
            out.append((modern(cond), fields, cell))
    return out


def key_of(fields):
    return ":".join(f.strip().lower() for f in fields)


def main():
    built = Image.open(SRC / "128x128.png").convert("RGBA")
    ours = {tuple(c) for c in json.loads((WORK / "cache" / "ours-cells.json").read_text())}
    tall_rows = tileset_map.TALL_ROWS

    # Keep the lines pointing at our art. A line the game would always
    # override (same thing, no condition, a later unconditional line) is
    # dropped, so each thing is listed once unless conditions are involved.
    kept, dropped = [], []
    for cond, fields, cell in entries():
        if cell in ours:
            kept.append((cond, fields, cell))
        elif fields[0] == "feat" and fields[1] == "NONE":
            kept.append((cond, fields, "blank"))
        else:
            dropped.append((cond, fields, cell))
    conditional = {key_of(f) for c, f, _ in kept if c != "1"}
    last = {}
    for i, (cond, fields, _) in enumerate(kept):
        if cond == "1" and key_of(fields) not in conditional:
            last[key_of(fields)] = i
    kept = [e for i, e in enumerate(kept)
            if e[0] != "1" or key_of(e[1]) in conditional or last[key_of(e[1])] == i]

    # New layout: ordinary tiles first, then the double-height ones in pairs
    # of rows (top half above, bottom half below), so the game's
    # double-height range covers only them.
    cells = list(OrderedDict.fromkeys(c for _, _, c in kept))
    normal = [c for c in cells if c == "blank" or c[1] not in tall_rows]
    tall = [c for c in cells if c != "blank" and c[1] in tall_rows]
    rows_normal = -(-len(normal) // COLS)
    rows_tall = -(-len(tall) // COLS)
    rows = rows_normal + 2 * rows_tall
    assert rows <= 128, rows
    sheet = Image.new("RGBA", (COLS * TILE, rows * TILE), (0, 0, 0, 0))
    where = {}
    for n, c in enumerate(normal):
        col, row = n % COLS, n // COLS
        where[c] = (col, row)
        if c == "blank":
            sheet.paste((0, 0, 0, 255), (col * TILE, row * TILE, (col + 1) * TILE, (row + 1) * TILE))
        else:
            x, y = c[0] * TILE, c[1] * TILE
            sheet.paste(built.crop((x, y, x + TILE, y + TILE)), (col * TILE, row * TILE))
    for n, c in enumerate(tall):
        col, row = n % COLS, rows_normal + 2 * (n // COLS) + 1
        where[c] = (col, row)
        x, y = c[0] * TILE, (c[1] - 1) * TILE
        sheet.paste(built.crop((x, y, x + TILE, y + 2 * TILE)), (col * TILE, (row - 1) * TILE))
    first_tall, last_tall = (rows_normal + 1, rows - 1) if tall else (0, 0)

    DST.mkdir(exist_ok=True)
    sheet.save(DST / SHEET, optimize=True)

    # The pref file
    names = {"feat": "Terrain", "trap": "Traps", "GF": "Spell effects",
             "monster": "Monsters", "object": "Objects", "flavor": "Flavours"}
    out = [f"# {NAME}: 128x128 tiles for Angband 4.2",
           "# Written by custom-tiles/build_lamplight.py; edit the build, not this file.",
           "# Player tiles depend on $RACE, $CLASS and $APPEARANCE (appearance needs",
           "# the modified game; plain Angband shows the masculine tiles).", ""]
    cond, kind = "1", None
    for c, fields, cell in kept:
        if fields[:2] == ["object", "bag"] and c == "1":
            c = MOD_ONLY
        if c != cond:
            out.append(f"?:{c}")
            cond = c
        if fields[0] != kind and cond == "1":
            kind = fields[0]
            out += ["", f"##### {names.get(kind, kind)} #####"]
        col, row = where[cell]
        out.append(f"{':'.join(fields)}:0x{0x80 + row:02X}:0x{0x80 + col:02X}")
    if cond != "1":
        out.append("?:1")
    (DST / PREF).write_text("\n".join(out) + "\n", encoding="utf-8")
    (DST / "Makefile").write_text(
        "MKPATH=../../../mk/\ninclude $(MKPATH)buildsys.mk\n\n"
        f"DATA = {SHEET} {PREF}\n\nPACKAGE = tiles/lamplight\n")
    add_to_list(first_tall, last_tall)

    report = coverage(kept, dropped)
    (WORK / "lamplight-coverage.txt").write_text(report, encoding="utf-8")
    print(f"{len(kept)} lines, {len(cells)} tiles, sheet {sheet.width}x{sheet.height} "
          f"({COLS} x {rows}), double height rows {first_tall}-{last_tall}")
    print(report.split("\n\n")[0])


def add_to_list(first, last):
    """Add or replace the Lamplight entry in lib/tiles/list.txt."""
    text = LIST.read_text(encoding="utf-8")
    entry = (f"name:{SERIAL}:{NAME}\ndirectory:lamplight\nsize:{TILE}:{TILE}:{SHEET}\n"
             f"pref:{PREF}\nextra:1:{first}:{last}\n")
    pat = re.compile(rf"^name:\d+:{NAME}\n(?:(?!name:).*\n)*", re.M)
    text = pat.sub(entry + "\n", text) if pat.search(text) else text.rstrip("\n") + "\n\n" + entry
    LIST.write_text(text, encoding="utf-8")
    mk = LIST.parent / "Makefile"
    m = mk.read_text()
    if "lamplight" not in m.split("SUBDIRS", 1)[1].split("\n", 1)[0]:
        mk.write_text(re.sub(r"^(SUBDIRS = .*)$", r"\1 lamplight", m, count=1, flags=re.M))


def records(path, field):
    """Values of 'field:' lines in a game data file, with the record's other
    fields gathered alongside."""
    recs, cur = [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split(":")
        if parts[0] == field:
            cur = {field: parts[1:]}
            recs.append(cur)
        elif cur is not None and parts[0] and parts[0] not in cur:
            cur[parts[0]] = parts[1:]
    return recs


def clean(name):
    return re.sub(r"[&~]", "", name).strip().lower()


def coverage(kept, dropped):
    have = {}
    for cond, fields, _ in kept:
        have.setdefault(fields[0], set()).add(
            ":".join(f.strip().lower() for f in fields[1:3]).replace("armour", "armor"))
    def has(kind, *parts):
        return ":".join(p.lower() for p in parts) in have.get(kind, set())

    gaps = {}
    def gap(section, what):
        gaps.setdefault(section, []).append(what)

    for r in records(GAMEDATA / "monster.txt", "name"):
        name = r["name"][0]
        if not any(k.split(":")[0] == clean(name) for k in have.get("monster", ())):
            gap("Monsters", name)

    flavoured = set()
    for line in (GAMEDATA / "flavor.txt").read_text().splitlines():
        if line.startswith("kind:"):
            flavoured.add(line.split(":")[1])
    for r in records(GAMEDATA / "object.txt", "name"):
        tval = r.get("type", ["?"])[0].replace("armour", "armor")
        name = clean(r["name"][0]).replace("armour", "armor")
        if tval in flavoured or name.startswith("<curse"):   # curses aren't drawn
            continue
        if not (has("object", tval, name) or has("object", tval, "*")):
            gap("Objects", f"{tval}: {r['name'][0]}")

    flv = {k.split(":")[0] for k in have.get("flavor", ())}
    for line in (GAMEDATA / "flavor.txt").read_text().splitlines():
        p = line.split(":")
        if p[0] in ("flavor", "fixed") and p[1] not in flv:
            gap("Flavours", f"{p[1]} ({':'.join(p[2:])})")

    for r in records(GAMEDATA / "terrain.txt", "code"):
        code = r["code"][0]
        if "mimic" in r:            # drawn as the terrain it mimics
            continue
        for light in LIGHTS:
            if not (has("feat", code, light) or has("feat", code, "*")):
                gap("Terrain", f"{code} ({light})")

    for r in records(GAMEDATA / "trap.txt", "name"):
        name = r["name"][-1]   # the game looks traps up by this second name
        if name == "no trap" or "INVISIBLE" in r.get("flags", [""])[0]:
            continue
        for light in LIGHTS:
            if not (has("trap", name, light) or has("trap", name, "*")):
                gap("Traps", f"{name} ({light})")

    default = has("GF", "*", "static")
    for r in records(GAMEDATA / "projection.txt", "code"):
        if r.get("type", [""])[0] != "element" and not r["code"][0].endswith("_WEAK"):
            continue
        code = r["code"][0]
        for d in ("static", "0", "45", "90", "135"):
            if not has("GF", code, d):
                gap("Spell effects" + (" (default tile covers these)" if default else ""),
                    f"{code} ({d})")

    lines = [f"Lamplight coverage: {sum(len(v) for v in gaps.values())} things have no tile"
             + "".join(f"\n  {k}: {len(v)}" for k, v in gaps.items())]
    for section, items in gaps.items():
        lines.append(f"{section}\n  " + "\n  ".join(items))
    lines.append(f"Dropped pref lines (cell not ours): {len(dropped)}\n  "
                 + "\n  ".join(f"{':'.join(f)}" + (f"   [if {c}]" if c != "1" else "")
                               for c, f, _ in dropped))
    return "\n\n".join(lines) + "\n"


if __name__ == "__main__":
    main()

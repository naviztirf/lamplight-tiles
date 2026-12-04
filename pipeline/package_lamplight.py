"""Make the Lamplight zip for plain Angband 4.2.6.

Usage: custom-tiles/.venv/bin/python custom-tiles/package_lamplight.py LIST
       (LIST is lib/tiles/list.txt from an unmodified 4.2.6 source)

The zip holds what goes in lib/tiles: the lamplight folder, a list.txt
with Lamplight added after the six tilesets 4.2.6 comes with, and the
readme (from lamplight-readme.txt) and the CC BY 4.0 licence. Line endings
are CRLF, which the game reads on every system and Notepad shows properly.
"""
import sys
import zipfile
from pathlib import Path
import re

import tileset_map

TILES = tileset_map.ROOT / "lib" / "tiles"
OUT = Path(__file__).parent / "dist" / "Lamplight-1.0-for-Angband-4.2.6.zip"

stock = Path(sys.argv[1]).read_text(encoding="utf-8")
ids = [int(n) for n in re.findall(r"^name:(\d+):", stock, re.M)]
assert ids == [1, 2, 3, 4, 5, 6], f"not an unmodified 4.2.6 list.txt: {ids}"
mine = re.search(r"^name:\d+:Lamplight\n((?:(?!name:).+\n)+)", (TILES / "list.txt").read_text(), re.M)
text = stock.rstrip() + "\n\nname:7:Lamplight\n" + mine.group(1)
crlf = lambda t: t.replace("\r\n", "\n").replace("\n", "\r\n")
OUT.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("Lamplight-README.txt",
               crlf((Path(__file__).parent / "lamplight-readme.txt").read_text(encoding="utf-8")))
    z.writestr("LICENSE.txt",
               crlf((Path(__file__).parent / "LICENSE-CC-BY-4.0.txt").read_text(encoding="utf-8")))
    z.writestr("list.txt", crlf(text))
    z.writestr("lamplight/graf-lamplight.prf",
               crlf((TILES / "lamplight" / "graf-lamplight.prf").read_text(encoding="utf-8")))
    z.write(TILES / "lamplight" / "lamplight-128.png", "lamplight/lamplight-128.png")
print(OUT, OUT.stat().st_size)

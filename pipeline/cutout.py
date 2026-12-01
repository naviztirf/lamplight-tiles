"""Cut every picked image out of its background with the isnet model.

Usage: custom-tiles/.venv-cutout/bin/python custom-tiles/cutout.py
(build_128.py runs this for you.)

Writes cache/cutout/<slug>.png (RGBA) for each generated/<slug>.png that has
no cut-out yet or has been re-picked since. It runs in its own Python 3.14
venv because rembg's dependencies have no Python 3.15 builds yet.

isnet keeps light and grey parts of a creature that the old flood fill
removed (grey snakes, pale bellies, ghosts), and drops the dirt patch FLUX
paints under the feet. About a second per image.
"""
from pathlib import Path

from PIL import Image
from rembg import new_session, remove

WORK = Path(__file__).resolve().parent
GEN = WORK / "generated"
OUT = WORK / "cache" / "cutout"
MODEL = "isnet-general-use"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    todo = [p for p in sorted(GEN.glob("*.png"))
            if not (OUT / p.name).exists()
            or (OUT / p.name).stat().st_mtime < p.stat().st_mtime]
    if not todo:
        return
    print(f"cutting out {len(todo)} image(s) with {MODEL}…", flush=True)
    session = new_session(MODEL)
    for n, path in enumerate(todo, 1):
        remove(Image.open(path), session=session).save(OUT / path.name)
        if n % 25 == 0 or n == len(todo):
            print(f"  {n}/{len(todo)}", flush=True)


if __name__ == "__main__":
    main()

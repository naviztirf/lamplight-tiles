"""Spell-effect tiles (gf.csv): a ball (burst) and a bolt for each element.

Each image is cut out as soon as it is made and dropped into the picker as
candidates/gf-<code>-<ball|bolt>/<seed>.png (shown over the floor), with the
see-through version in .../cut/<seed>.png for the build.

  glow  - painted on black; alpha comes from brightness (keeps soft glows)
  ink   - painted on white; alpha comes from darkness (smoke, shadow)
  solid - painted on white; cut out with isnet (rocks, shards, arrows)

Usage: .venv/bin/python gen_gf.py   (skips images that already exist)
"""
import base64, csv, subprocess, sys, time
from pathlib import Path

from PIL import Image

sys.argv = sys.argv[:1]
WORK = Path(__file__).resolve().parent
sys.path.insert(0, str(WORK))
import batch_drawthings as bd

RAW = WORK / "cache" / "gf"
ONLY = set(filter(None, __import__("os").environ.get("GF_ONLY", "").split(",")))
FORM = __import__("os").environ.get("GF_FORM", "")
CAND = WORK / "candidates"
FLOOR = Image.open(WORK / "terrain" / "FLOOR.png").convert("RGBA")
SEEDS = tuple(int(x) for x in __import__("os").environ.get("GF_SEEDS", "101,202,303").split(","))

STYLE = ("Glowing magical spell effect, a detailed painterly digital illustration in a realistic dark fantasy style. "
         "{subject}. Small in the centre of a large, plain, pure {bg} background with wide empty space all around it; "
         "the {bg} background is one single flat colour from edge to edge.")
FORMS = {
    "ball": "{look}, bursting outward in a round explosion, a roughly spherical ball of {name} alone in the centre",
    "bolt": ("{look}, shaped as a single horizontal magical bolt flying from left to right: a bright, compact head at the "
             "right and a tapering trail streaming out behind it to the left, long and slender, centred"),
}
SPECIAL = {
    ("ARROW", "ball"): ("a ball of arrows: dozens of wooden arrows with steel heads and grey goose-feather fletching bursting outward from a single "
                        "central point in every direction, evenly spread all the way round like the spokes of a round starburst"),
    ("METEOR", "ball"): ("a round, blazing chunk of molten rock exploding exactly in the centre, fire and embers bursting out evenly all the way "
                         "around it in a symmetrical ring of flame"),
    ("ARROW", "bolt"): "a single wooden arrow with a steel head and grey goose-feather fletching, lying perfectly horizontal and pointing to the right",
}


def unpremultiply(rgb, alpha, base):
    """Colour of a layer that, at this alpha over `base`, gives `rgb`."""
    r, g, b = (list(ch.getdata()) for ch in rgb.split())
    a = list(alpha.getdata())
    def fix(c, al):
        if al < 3:
            return 0
        return max(0, min(255, round((c - base * (1 - al / 255)) * 255 / al)))
    chans = [Image.new("L", rgb.size) for _ in range(3)]
    for ch, data in zip(chans, (r, g, b)):
        ch.putdata([fix(c, al) for c, al in zip(data, a)])
    return Image.merge("RGBA", (*chans, alpha))


def cut(src, mode, dst):
    im = Image.open(src).convert("RGB")
    if mode == "solid":
        subprocess.run([str(WORK / ".venv-cutout/bin/python"), str(WORK / "cache/envlab/isnet_traps.py"),
                        str(src), str(dst)], check=True)
        c = Image.open(dst).convert("RGBA")
        c.putalpha(c.getchannel("A").point(lambda v: 0 if v < 40 else v))
    else:
        small = im.resize((384, 384), Image.LANCZOS)
        if mode == "glow":
            alpha = Image.new("L", small.size)
            alpha.putdata([max(0, min(255, round((max(p) - 14) * 1.15)))
                           for p in small.getdata()])
            c = unpremultiply(small, alpha, 0)
        else:  # ink
            alpha = Image.new("L", small.size)
            alpha.putdata([max(0, min(255, round((255 - min(p) - 14) * 1.15)))
                           for p in small.getdata()])
            c = unpremultiply(small, alpha, 255)
    bb = c.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
    c = c.crop(bb) if bb else c
    c.save(dst)
    return c


def preview(c, form):
    k = (112 if form == "ball" else 120) / max(c.size)
    c = c.resize((max(1, round(c.width * k)), max(1, round(c.height * k))), Image.LANCZOS)
    t = FLOOR.copy()
    t.alpha_composite(c, ((128 - c.width) // 2, (128 - c.height) // 2))
    return t.convert("RGB")


def main():
    rows = list(csv.DictReader((WORK / "gf.csv").open(encoding="utf-8")))
    opts = bd.api("/sdapi/v1/options", timeout=10)
    RAW.mkdir(parents=True, exist_ok=True)
    for seed in SEEDS:                     # a full pass per seed: every tile gets an option early
        for r in rows:
            if ONLY and r["code"] not in ONLY:
                continue
            bg = "black" if r["mode"] == "glow" else "white"
            for form, text in FORMS.items():
                if FORM and form != FORM:
                    continue
                slug = f"gf-{r['code'].lower()}-{form}"
                raw = RAW / f"{slug}-{seed}.png"
                folder = CAND / slug
                if not raw.exists():
                    subject = SPECIAL.get((r["code"], form)) or text.format(look=r["look"], name=r["name"])
                    body = {k: opts[k] for k in bd.KEEP if k in opts}
                    body.update(bd.QWEN_LIGHTNING)
                    body.update(prompt=STYLE.format(subject=subject[0].upper() + subject[1:], bg=bg),
                                negative_prompt="", seed=seed, width=768, height=768,
                                batch_count=1, batch_size=1)
                    t = time.time()
                    res = bd.api("/sdapi/v1/txt2img", body, timeout=1800)
                    raw.write_bytes(base64.b64decode(res["images"][0]))
                    print(raw.name, f"{time.time() - t:.0f}s", flush=True)
                if not (folder / f"{seed}.png").exists():
                    (folder / "cut").mkdir(parents=True, exist_ok=True)
                    c = cut(raw, r["mode"], folder / "cut" / f"{seed}.png")
                    preview(c, form).save(folder / f"{seed}.png")


if __name__ == "__main__":
    main()

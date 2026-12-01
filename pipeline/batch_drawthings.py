"""Generate candidate images for prompts.csv through Draw Things' HTTP API.

Setup: in Draw Things, pick the model and settings you want (FLUX.1 schnell,
steps etc.), then turn on the HTTP API server (port 7860). This script uses
whatever the app is set to and only changes prompt, size and seed.

Usage:
  python3 batch_drawthings.py --test          one image, to check it works
  python3 batch_drawthings.py                 everything still to do
  python3 batch_drawthings.py --kind player   only player tiles
  python3 batch_drawthings.py --from 133 --to 300 --variants 4
  python3 batch_drawthings.py --only kobold,cave-orc
  python3 batch_drawthings.py --port 7859   if the API server uses another port

Candidates are saved to candidates/<slug>/<slug>-<seed>.png: 5 per player
tile, 3 per monster and 2 per item unless --variants says otherwise. A tile is
skipped once it has enough candidates, or once you've picked one in the
review tool (generated/<slug>.png exists). Tiles marked "redo" in the review
tool get their old candidates moved to candidates/<slug>/rejected/ and new
seeds, and any notes typed with the redo (candidates/<slug>/NOTES.txt) are
added to that tile's prompt. Safe to stop with Ctrl-C and restart; it
carries on where it left off. The Mac is kept awake while it runs.
"""
import argparse
import re
import base64
import csv
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zlib
from pathlib import Path

from make_prompts import HUMANOIDS, weapon_variants

WORK = Path(__file__).resolve().parent
PROMPTS = WORK / "prompts.csv"
STYLE = WORK / "style.txt"
ITEM_STYLE = WORK / "style-items.txt"
CANDIDATES = WORK / "candidates"
PICKED = WORK / "generated"
API = "http://127.0.0.1:{port}"
port = 7860

# App settings passed through to each request. Echoing back everything the
# options endpoint returns fails: it reports some fields as 0 that the
# txt2img endpoint then rejects.
KEEP = ("model", "steps", "sampler", "guidance_scale", "guidance_embed",
        "speed_up_with_guidance_embed", "shift", "resolution_dependent_shift",
        "seed_mode", "loras", "sharpness", "clip_skip")


# Qwen-Image 2512 with the 4-step Lightning LoRA: about 2 minutes an image and
# far better at following unusual details than FLUX schnell.
QWEN_LIGHTNING = dict(
    model="qwen_image_2512_q6p.ckpt", steps=4, sampler="Euler A Trailing",
    guidance_scale=1.0, resolution_dependent_shift=True,
    loras=[{"file": "qwen_image_2512_lightning_4_step_v1.0_lora_f16.ckpt", "weight": 1.0}])


def api(path, body=None, timeout=900):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API.format(port=port) + path, data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def seeds_for(slug, start, count):
    base = zlib.crc32(slug.encode()) % 2_000_000_000
    return [(base + k * 7919) % 2_147_483_647 for k in range(start, start + count)]


# Big creatures filled the frame and were cut off: the framing in the style
# comes last, where FLUX weighs it least. For these a framing sentence goes
# first, with a pose that fits the canvas (dragons on a portrait canvas
# rear up instead of stretching out sideways).
WINGED = {"dragon", "ancient dragon"}
# Dragons with no wings in Tolkien: the framing must not mention wings either
WINGLESS = {"glaurung-father-of-the-dragons", "scatha-the-worm", "itangast-the-fire-drake"}
FLYERS = {"bat", "bird"}
STANDING = {"troll", "giant", "ogre", "golem", "yeti", "Morgoth", "major demon", "ainu"}
LONG = {"hydra", "reptile", "quadruped", "hybrid", "tree"}


# Game names that draw the wrong animal (a real basilisk is an iguana-like lizard)
PROMPT_NAME = {"basilisk": "creature", "greater-basilisk": "creature",
               "manticore": "creature",
               "scatha-the-worm": "great wyrm", "dreadmaster": "ghost",
               "osyluth": "bone demon", "glaurung-father-of-the-dragons": "great dragon",
               "dwar-dog-lord-of-waw": "Ringwraith",
               "will-o-the-wisp": "ball of glowing light",
               "serpent-sauron": "crowned serpent", "xorn": "creature", "xaren": "creature"}


# Snake-bodied demons: framed like nagas, not "head to toe"/"soles of its feet"
SERPENT_TAILED = {"marilith"}


def prompt_name(row):
    return PROMPT_NAME.get(row["slug"], row["name"])


def framing_first(row):
    base, tall = row["base"], row.get("tall") == "yes"
    if row["kind"] == "player":
        return ("A zoomed-out, distant view of the whole figure, small in the middle of "
                "the picture, from the top of the head to the soles of the feet, with wide "
                "empty space on every side, every part of it well inside the picture.")
    if row["slug"] in SERPENT_TAILED:
        extent = "from the top of her head to the tip of her tail"
    elif row["slug"] in WINGLESS:
        extent = "its long, heavy body stretched out low along the ground, with all four legs and its whole tail"
    elif "wyrm" in row["name"]:
        # Wyrms are giant serpents with dragon heads, not winged dragons
        extent = "its long serpent body coiled up beneath its raised head"
    elif base in WINGED:
        extent = ("rearing up on its hind legs, its wings folded tight against its "
                  "back and its long tail curled around its feet" if tall else
                  "crouched on all fours, its wings folded against its back and its "
                  "tail curled in beside it")
    elif base in FLYERS:
        extent = "its wings half-folded, both wingtips and its feet well inside the picture"
    elif base in STANDING:
        extent = "the whole figure from the top of its head to the soles of its feet"
    elif base == "tree":
        extent = "the whole tree from its roots to the top of its crown"
    elif base in LONG:
        # Not "nose to tail": that gave a tail to werebears, trees and others
        extent = "the whole creature from one end to the other, with all of its legs and feet"
    else:
        return ""
    return (f"A zoomed-out, distant view of the whole {prompt_name(row)}, small in the "
            f"middle of the picture, {extent}, with wide empty space on every side, "
            "every part of it well inside the picture.")


def touches_edge(data, background, limit=0.02):
    """True when the subject runs into the edge of the picture (the
    background colour doesn't go all the way round)."""
    try:
        import io
        from PIL import Image, ImageChops
    except ImportError:          # no Pillow: skip the check
        return False
    im = Image.open(io.BytesIO(data)).convert("RGB")
    ref = (255, 255, 255) if background == "white" else (0, 0, 0)
    diff = ImageChops.difference(im, Image.new("RGB", im.size, ref)).convert("L")
    mask = diff.point(lambda v: 255 if v > 40 else 0)
    w, h, b = im.width, im.height, 6
    hits = total = 0
    for box in ((0, 0, w, b), (0, h - b, w, h), (0, 0, b, h), (w - b, 0, w, h)):
        strip = mask.crop(box)
        hits += strip.histogram()[255]
        total += strip.width * strip.height
    return hits / total > limit


EDGE_TRIES = 6


def reframe(data, body, row):
    """Still cut off after EDGE_TRIES seeds: shrink the picture onto a plain
    background and repaint it all at high strength, so the model finishes the
    cut-off parts in the empty space while keeping the smaller framing.
    Returns the new image, or None if it is still cut off."""
    import io
    from PIL import Image
    bg = (255, 255, 255) if row["background"] == "white" else (0, 0, 0)
    im = Image.open(io.BytesIO(data)).convert("RGB")
    for scale in (0.68, 0.55, 0.45):
        small = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        canvas = Image.new("RGB", im.size, bg)
        canvas.paste(small, ((im.width - small.width) // 2, (im.height - small.height) // 2))
        buf = io.BytesIO()
        canvas.save(buf, "PNG")
        try:
            result = api("/sdapi/v1/img2img", dict(body, init_images=[base64.b64encode(buf.getvalue()).decode()],
                                                   strength=0.92))
            out = base64.b64decode(result["images"][0])
        except Exception as e:
            print(f"  ! {row['slug']} reframe: {e}", flush=True)
            return None
        if not touches_edge(out, row["background"], limit=0.002):
            print(f"  {row['slug']} reframed at {scale:.0%}", flush=True)
            return out
    # Nothing came out perfectly clean: the smallest repaint is still the least cut off
    print(f"  {row['slug']} reframed at {scale:.0%}, still near the edge", flush=True)
    return out


def prompt_for(row, style, index=0):
    """The full prompt for candidate number index of a tile, and the weapon
    variants it uses (see WEAPONS in make_prompts.py)."""
    notes_file = CANDIDATES / row["slug"] / "NOTES.txt"
    notes = " ".join(notes_file.read_text().split()) if notes_file.exists() else ""
    if notes:
        notes = notes[0].upper() + notes[1:] + ("" if notes[-1] in ".!?" else ".")
    # Notes go first: FLUX gives the start of a prompt the most weight.
    subject = " ".join(t for t in (framing_first(row), notes, row["subject"]) if t)
    # "Figure ... head to toe" makes FLUX add a person to eyes, jellies and
    # the like, so only bodies with legs are framed that way.
    if row["kind"] == "item":
        style = ITEM_STYLE.read_text().strip()
        framing = "It is the only thing in the picture, shown whole"
    elif row["slug"] in SERPENT_TAILED:
        framing = f"The {prompt_name(row)} is the only thing in the picture, shown whole"
    elif row["kind"] == "player" or row["base"] in HUMANOIDS:
        framing = "A single figure shown in full from head to toe"
    elif row["base"] == "quylthulg":
        # Their names (demonic, draconic, master...) put a figure on the heap.
        framing = "The heap of flesh is the only thing in the picture, shown whole"
    else:
        framing = f"The {prompt_name(row)} is the only thing in the picture, shown whole"
    prompt = f"{subject} {style.format(background=row['background'], framing=framing)}".strip()
    weapon_file = CANDIDATES / row["slug"] / "WEAPON.txt"
    if weapon_file.exists():
        # Named in the picker: it takes the place of every weapon in the prompt
        # (shields stay), so the figure doesn't end up holding two.
        named = " ".join(weapon_file.read_text().split())
        prompt = re.sub(r"\[(?!shield\])\w+\]", named, prompt)
    prompt, weapons = weapon_variants(prompt, row["slug"], index)
    if weapon_file.exists():
        weapons = [named] + [w for w in weapons if "shield" in w]
    if row["kind"] == "player" and weapons:
        # Characters kept growing a second weapon (a sheathed sword, one in each hand)
        prompt = prompt.replace(" Realistic dark fantasy",
                                f" The only weapon anywhere on the character is {weapons[0]}."
                                " Realistic dark fantasy", 1)
    return prompt, weapons


def pending(rows, args):
    for row in rows:
        order, slug = int(row["order"]), row["slug"]
        if args.only and slug not in args.only:
            continue
        if args.kind and row["kind"] != args.kind:
            continue
        if not (args.start <= order <= args.end):
            continue
        if (PICKED / f"{slug}.png").exists() and not args.only:
            continue
        folder = CANDIDATES / slug
        if args.fresh or (folder / "REDO").exists():
            rejected = folder / "rejected"
            rejected.mkdir(exist_ok=True)
            for f in [*folder.glob("*.png"), *folder.glob("v1/*.png")]:
                f.rename(rejected / f.name)
            (folder / "REDO").unlink(missing_ok=True)
        want = args.variants or {"player": 5, "item": 2}.get(row["kind"], 3)
        have = len(list(folder.glob("*.png"))) if folder.exists() else 0
        if have < want:
            # Older candidates (rejected/, v1/) used earlier seeds; skip past them.
            used = have + len(list(folder.glob("*/*.png"))) if folder.exists() else 0
            yield row, used, seeds_for(slug, used, want - have)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", action="store_true", help="generate one image and stop")
    ap.add_argument("--variants", type=int, default=None,
                    help="candidates per tile (default 5 players, 3 monsters, 2 items)")
    ap.add_argument("--kind", choices=["player", "monster", "item"])
    ap.add_argument("--from", dest="start", type=int, default=1)
    ap.add_argument("--to", dest="end", type=int, default=10**6)
    ap.add_argument("--only", type=lambda s: set(s.split(",")), default=None)
    ap.add_argument("--steps", type=int, default=None,
                    help="sampling steps (default: whatever Draw Things is set to)")
    ap.add_argument("--fresh", action="store_true",
                    help="set aside the existing candidates of every unpicked tile and start over")
    ap.add_argument("--qwen", action="store_true",
                    help="use Qwen-Image + Lightning LoRA instead of the app's settings")
    ap.add_argument("--port", type=int, default=7860, help="Draw Things API port (default 7860)")
    args = ap.parse_args()
    global port
    port = args.port

    try:
        options = api("/sdapi/v1/options", timeout=10)
    except (urllib.error.URLError, OSError) as e:
        sys.exit(f"Can't reach Draw Things at {API.format(port=port)} ({e}).\n"
                 "Open Draw Things and turn on its API server with protocol HTTP "
                 "(not gRPC); use --port if it isn't on 7860.")
    if args.qwen:
        options.update(QWEN_LIGHTNING)
    if args.steps:
        options["steps"] = args.steps
    print("Draw Things settings in use:",
          {k: options[k] for k in ("model", "steps", "guidance_scale", "sampler", "loras", "shift")
           if k in options})

    # Keep the Mac awake for as long as this process runs.
    subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])

    style = STYLE.read_text().strip()
    rows = list(csv.DictReader(PROMPTS.open(encoding="utf-8")))
    jobs = list(pending(rows, args))
    total = sum(len(s) for _, _, s in jobs)
    if args.test:
        jobs, total = jobs[:1], 1
        jobs = [(jobs[0][0], jobs[0][1], jobs[0][2][:1])] if jobs else []
    print(f"{len(jobs)} tiles, {total} images to make\n")

    done, started = 0, time.time()
    for row, first, seeds in jobs:
        folder = CANDIDATES / row["slug"]
        folder.mkdir(parents=True, exist_ok=True)
        for index, seed in enumerate(seeds, first):
            prompt, weapons = prompt_for(row, style, index)
            body = {k: options[k] for k in KEEP if k in options}
            body.update({
                "prompt": prompt, "negative_prompt": "",
                "seed": seed, "width": int(row["width"]), "height": int(row["height"]),
                "batch_count": 1, "batch_size": 1,
            })
            first_seed = seed
            for tryno in range(EDGE_TRIES):
                seed = first_seed + tryno * 104729
                body["seed"] = seed
                for attempt in (1, 2):
                    try:
                        result = api("/sdapi/v1/txt2img", body)
                        image = base64.b64decode(result["images"][0])
                        break
                    except Exception as e:  # keep the overnight run going
                        print(f"  ! {row['slug']} seed {seed} attempt {attempt}: {e}")
                        image = None
                        time.sleep(10)
                if (not image or tryno == EDGE_TRIES - 1
                        or not touches_edge(image, row["background"])):
                    break
                # Cut off at the edge: keep it aside and try another seed
                edge = folder / "edge"
                edge.mkdir(exist_ok=True)
                (edge / f"{row['slug']}-{seed}.png").write_bytes(image)
                print(f"  {row['slug']} seed {seed} touches the edge, trying again", flush=True)
            if image and touches_edge(image, row["background"]):
                image = reframe(image, body, row) or image
            done += 1
            if image:
                name = f"{row['slug']}-{seed}.png"
                (folder / name).write_bytes(image)
                if weapons:   # shown under the candidate in review.py
                    log = folder / "weapons.json"
                    held = json.loads(log.read_text()) if log.exists() else {}
                    held[name] = weapons
                    log.write_text(json.dumps(held, indent=1))
            rate = (time.time() - started) / done
            eta = rate * (total - done) / 3600
            print(f"[{done}/{total}] #{row['order']} {row['name']}  "
                  f"({rate:.0f}s/image, ~{eta:.1f}h left)", flush=True)
    print("\nFinished.")


if __name__ == "__main__":
    main()

"""Instruction edit of one image with the edit model selected in Draw Things.
edit_image.py src.png out_prefix strength seeds... ; instruction on stdin.
The model is NOT set here: select Qwen-Image-Edit in the Draw Things app first
(switching models over the API crashed Draw Things once)."""
import base64, io, sys, json
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import batch_drawthings as b
src, prefix, strength = sys.argv[1], sys.argv[2], float(sys.argv[3])
seeds = [int(s) for s in sys.argv[4:]] or [1]
prompt = sys.stdin.read().strip()
im = Image.open(src).convert("RGB")
buf = io.BytesIO(); im.save(buf, "PNG")
options = b.api("/sdapi/v1/options", timeout=10)
def tidy():
    """Keep the picker clean: once new candidates exist, set older ones aside in rejected/."""
    folder = Path(prefix).resolve().parent
    if folder.parent.name != "candidates": return
    (folder / "REDO").unlink(missing_ok=True)   # else the picker hides the new options
    for f in [*folder.glob("*.png"), *folder.glob("v1/*.png")]:
        if f.parent.name == "v1" or not f.name.startswith(Path(prefix).name + "-"):
            (folder / "rejected").mkdir(exist_ok=True); f.rename(folder / "rejected" / f.name)
print("model selected in Draw Things:", options.get("model"), "| steps", options.get("steps"),
      "| loras", [l.get("file") for l in options.get("loras") or []], flush=True)
for seed in seeds:
    body = {k: options[k] for k in b.KEEP if k in options}
    body.update(prompt=prompt, negative_prompt="", seed=seed, width=im.width, height=im.height,
                batch_count=1, batch_size=1, init_images=[base64.b64encode(buf.getvalue()).decode()],
                strength=strength)
    r = b.api("/sdapi/v1/img2img", body)
    out = f"{prefix}-{seed}.png"
    Path(out).write_bytes(base64.b64decode(r["images"][0])); print("wrote", out, flush=True); tidy()

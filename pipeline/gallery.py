"""Tile gallery: every tile the game uses, read from the installed tileset.

Served by review.py at http://localhost:8765/gallery. It reads the same
files Angband reads (lib/tiles/custom128: graf-shb-dark.prf, then the
xtra-shb.prf it includes, and 128x128.png), so what you see is what the game
draws, shown over the floor at the size you pick.

Flags you set in the gallery are a to-do list only: they go to
cache/gallery-flags.json and never touch picks or start a redo.
"""
import csv
import io
import json
import re
import time
from pathlib import Path

from PIL import Image

WORK = Path(__file__).resolve().parent
TILES = WORK.parent / "lib" / "tiles" / "custom128"
SHEET = TILES / "128x128.png"
FLAGS = WORK / "cache" / "gallery-flags.json"
PICKED = WORK / "generated"
CELL = 128

_sheet = {"mtime": 0, "image": None}


def _tall_rows():
    """Sheet rows holding double-height tiles (list.txt "extra:alpha:first:last"):
    the game draws their top half from the row above."""
    block = (TILES.parent / "list.txt").read_text().split("directory:custom128", 1)[1]
    _, _, first, last = re.search(r"extra:(\d+):(\d+):(\d+)", block).group(0).split(":")
    return range(int(first), int(last) + 1)


TALL = _tall_rows()


def sheet():
    """The tile sheet, reloaded whenever the build rewrites it."""
    mtime = SHEET.stat().st_mtime
    if _sheet["mtime"] != mtime:
        im = Image.open(SHEET)
        im.load()
        _sheet.update(mtime=mtime, image=im)
    return _sheet["image"]


def tile_png(attr, char):
    row, col = attr - 0x80, char - 0x80
    top = row - 1 if row in TALL else row
    im = sheet().crop((col * CELL, top * CELL, (col + 1) * CELL, (row + 1) * CELL))
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


def _player_label(cond):
    """'[AND [EQU $CLASS Mage] [EQU $RACE Dwarf] [EQU $GENDER Female] ]' -> readable."""
    found = dict(re.findall(r"EQU \$(\w+) ([^\]]+?)\s*\]", cond))
    who = found.get("APPEARANCE") or {"Female": "Feminine", "Male": "Masculine"}.get(found.get("GENDER", ""), "Masculine")
    return " ".join(x for x in (who, found.get("RACE", "(any race)"), found.get("CLASS", "")) if x)


def _read(path, out, cond=None):
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.split(" #", 1)[0].strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("%:"):
            _read(TILES / line[2:], out, cond)
            continue
        if line.startswith("?:"):
            cond = line[2:]
            continue
        parts = line.split(":")
        try:
            attr, char = int(parts[-2], 16), int(parts[-1], 16)
        except (ValueError, IndexError):
            continue
        kind = parts[0]
        if kind == "monster" and parts[1] == "<player>":
            key, group, name, variant = f"player:{cond}", "Characters", _player_label(cond or ""), ""
        elif kind == "monster":
            key, group, name, variant = f"monster:{parts[1]}", "Monsters", parts[1], ""
        elif kind == "object":
            key, group, name, variant = f"object:{parts[1]}:{parts[2]}", "Items", parts[2], parts[1]
        elif kind == "feat":
            key, group, name, variant = f"feat:{parts[1]}:{parts[2]}", "Terrain", parts[1], parts[2]
        elif kind == "trap":
            key, group, name, variant = f"trap:{parts[1]}:{parts[2]}", "Traps", parts[1], parts[2]
        elif kind == "GF":
            key, group, name, variant = f"GF:{parts[1]}:{parts[2]}", "Spells", parts[1], parts[2]
        else:
            continue
        # Later lines (xtra-shb.prf) override earlier ones, as in the game.
        out[key] = dict(key=key, group=group, name=name, variant=variant,
                        attr=attr, char=char, custom=path.name == "xtra-shb.prf",
                        tall=(attr - 0x80) in TALL)


def _slugs():
    """Picker rows by lower-case name, to mark which tiles are your own art."""
    names = {}
    for r in csv.DictReader((WORK / "prompts.csv").open(encoding="utf-8")):
        names[r["name"].lower()] = r["slug"]
    return names


def entries():
    out = {}
    _read(TILES / "graf-shb-dark.prf", out)
    slugs = _slugs()
    for e in out.values():
        slug = slugs.get(e["name"].lower()) or slugs.get(e["name"].strip("<>").lower())
        if e["group"] in ("Monsters", "Items") and slug:
            e["slug"] = slug
            e["custom"] = (PICKED / f"{slug}.png").exists()
    # Hide tiles that only show the empty "NONE" cell, and lines the game
    # never uses because later, more specific lines replace them.
    return [e for e in out.values()
            if e["name"] not in ("NONE",) and not _shadowed(e, out)]


LIGHTS = ("torch", "los", "lit", "dark")


def _shadowed(e, out):
    kind = e["key"].split(":", 1)[0]
    if kind in ("feat", "trap") and e["variant"] == "*":
        # Replaced in every lighting state
        return all(f"{kind}:{e['name']}:{l}" in out for l in LIGHTS)
    if kind == "GF" and "|" in e["name"]:
        # Shockbolt's grouped line, replaced element by element
        return all(f"GF:{n.strip()}:{e['variant']}" in out for n in e["name"].split("|"))
    if e["key"] == "player:None":
        # The no-race fallback: every race has its own line
        return True
    return False


def floors():
    out = {}
    _read(TILES / "graf-shb-dark.prf", out)
    return {light: [out[f"feat:FLOOR:{light}"]["attr"], out[f"feat:FLOOR:{light}"]["char"]]
            for light in ("lit", "torch", "dark") if f"feat:FLOOR:{light}" in out}


def load_flags():
    return json.loads(FLAGS.read_text()) if FLAGS.exists() else {}


def save_flag(body):
    flags = load_flags()
    key = body["key"]
    if body.get("clear"):
        flags.pop(key, None)
    else:
        flags[key] = dict(kind=body.get("kind", ""), note=body.get("note", "").strip(),
                          name=body.get("name", ""), group=body.get("group", ""),
                          time=time.strftime("%Y-%m-%d %H:%M"))
    FLAGS.write_text(json.dumps(flags, indent=1, ensure_ascii=False))
    return flags


PAGE = r"""<!doctype html>
<html><head><meta charset="utf-8"><title>Tile Gallery</title>
<style>
:root { --bg:#16161a; --panel:#222228; --text:#e8e6e1; --muted:#9a978f; --accent:#d9a441; --flag:#e0564a; }
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--text); font:14px/1.4 -apple-system, system-ui, sans-serif; }
header { position:sticky; top:0; z-index:5; background:var(--panel); padding:10px 16px; display:flex; flex-wrap:wrap; gap:10px 16px; align-items:center; border-bottom:1px solid #333; }
header h1 { font-size:16px; margin:0 8px 0 0; }
.tabs button, select, input[type=search] { background:#2e2e36; color:var(--text); border:1px solid #444; border-radius:6px; padding:5px 10px; font:inherit; }
.tabs button.on { background:var(--accent); color:#1a1a1a; border-color:var(--accent); }
.tabs { display:flex; flex-wrap:wrap; gap:4px; }
label { color:var(--muted); display:flex; gap:6px; align-items:center; }
#count { color:var(--muted); margin-left:auto; }
main { padding:12px 16px 40px; }
h2 { font-size:14px; color:var(--accent); margin:18px 0 8px; font-weight:600; }
.grid { display:flex; flex-wrap:wrap; gap:8px; }
.cell { width:calc(var(--s) + 8px); cursor:pointer; text-align:center; align-self:flex-end; }
.cell .t { position:relative; width:var(--s); height:var(--s); margin:0 auto; outline:1px solid #333; }
.cell .t img { position:absolute; inset:0; width:100%; height:100%; image-rendering:auto; }
.cell .t.tall { height:calc(var(--s) * 2); outline:0; }
.cell .t.tall .g { position:absolute; left:0; right:0; bottom:0; height:var(--s); outline:1px solid #333; }
.cell .t.tall .g img { position:absolute; inset:0; }
.cell .n { font-size:11px; color:var(--muted); margin-top:3px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.cell.flagged .t { outline:3px solid var(--flag); }
.cell.flagged .n { color:var(--flag); }
.cell .mine { position:absolute; bottom:calc(var(--s) - 9px); left:2px; width:7px; height:7px; border-radius:50%; background:var(--accent); z-index:2; }
dialog { background:var(--panel); color:var(--text); border:1px solid #555; border-radius:10px; width:min(420px, 92vw); }
dialog img { width:128px; height:128px; }
dialog .big { position:relative; width:256px; height:256px; margin:0 auto 10px; }
dialog .big img { position:absolute; inset:0; width:100%; height:100%; }
dialog .big.tall { width:128px; height:256px; }
dialog .big.tall .g { position:absolute; left:0; right:0; bottom:0; height:128px; }
dialog textarea { width:100%; height:70px; background:#2e2e36; color:var(--text); border:1px solid #444; border-radius:6px; font:inherit; padding:6px; }
dialog .kinds { display:flex; flex-wrap:wrap; gap:6px; margin:8px 0; }
dialog .kinds button { background:#2e2e36; color:var(--text); border:1px solid #444; border-radius:6px; padding:4px 8px; font:inherit; cursor:pointer; }
dialog .kinds button.on { background:var(--flag); border-color:var(--flag); }
dialog .row { display:flex; gap:8px; justify-content:flex-end; margin-top:10px; }
dialog .row button { padding:6px 14px; border-radius:6px; border:0; font:inherit; cursor:pointer; }
.save { background:var(--accent); color:#1a1a1a; } .clear { background:#444; color:var(--text); } .close { background:transparent; color:var(--muted); }
.meta { color:var(--muted); font-size:12px; }
</style></head><body>
<header>
  <h1>Tile Gallery</h1>
  <div class="tabs" id="tabs"></div>
  <input type="search" id="q" placeholder="Search names">
  <label>Size <input type="range" id="size" min="24" max="128" step="4" value="64"> <span id="sv">64</span>px</label>
  <label>Ground <select id="ground"><option value="lit">Lit floor</option><option value="torch">Torchlit floor</option><option value="dark">Dark floor</option><option value="black">Black</option></select></label>
  <label>Show <select id="show"><option value="all">All tiles</option><option value="mine">My art only</option><option value="shock">Shockbolt only</option><option value="flagged">Flagged</option></select></label>
  <span id="count"></span>
</header>
<main id="main"></main>
<dialog id="dlg">
  <div class="big" id="big"></div>
  <div><b id="dn"></b> <span class="meta" id="dm"></span></div>
  <div class="kinds" id="kinds"></div>
  <textarea id="note" placeholder="What's wrong? (optional)"></textarea>
  <div class="row"><button class="close" id="cancel">Cancel</button><button class="clear" id="unflag">Remove flag</button><button class="save" id="save">Flag</button></div>
</dialog>
<script>
const GROUPS = ["Characters","Monsters","Items","Terrain","Traps","Spells"];
const KINDS = ["Bad cut-out (halo, edges, leftover background)","Too small / off-centre","Hard to read at this size","Wrong look – redo the art","Other"];
let data = [], flags = {}, floors = {}, group = "Monsters", cur = null;
const $ = id => document.getElementById(id);
const tileURL = e => `/gtile/${e.attr}/${e.char}.png`;
const store = (k, v) => { try { v === undefined ? (v = localStorage.getItem("gal-"+k)) : localStorage.setItem("gal-"+k, v); } catch (e) {} return v; };

function groundImg() {
  const g = $("ground").value;
  return floors[g] ? `<img src="/gtile/${floors[g][0]}/${floors[g][1]}.png" alt="">` : "";
}
function render() {
  const s = +$("size").value; document.body.style.setProperty("--s", s + "px"); $("sv").textContent = s;
  document.body.style.setProperty("--ground", $("ground").value === "black" ? "#000" : "transparent");
  const q = $("q").value.trim().toLowerCase(), show = $("show").value, ground = groundImg();
  let list = data.filter(e => (group === "All" || e.group === group)
    && (!q || (e.name + " " + e.variant).toLowerCase().includes(q))
    && (show === "all" || (show === "mine" && e.custom) || (show === "shock" && !e.custom) || (show === "flagged" && flags[e.key])));
  const byGroup = {};
  for (const e of list) (byGroup[e.group] ||= []).push(e);
  let html = "";
  for (const g of GROUPS) if (byGroup[g]) {
    html += (group === "All" ? `<h2>${g} (${byGroup[g].length})</h2>` : "") + '<div class="grid">';
    for (const e of byGroup[g]) {
      const label = e.variant && e.group !== "Items" ? `${e.name} · ${e.variant}` : e.name;
      html += `<div class="cell${flags[e.key] ? " flagged" : ""}" data-k="${encodeURIComponent(e.key)}" title="${label.replace(/"/g,"&quot;")}${flags[e.key] ? " — " + flags[e.key].kind : ""}">
        <div class="t${e.tall ? " tall" : ""}" style="${e.tall ? "" : "background:var(--ground)"}">${e.custom ? '<span class="mine" title="Your art"></span>' : ""}${e.tall ? `<div class="g" style="background:var(--ground)">${ground}</div>` : ground}<img loading="lazy" src="${tileURL(e)}" alt=""></div>
        <div class="n">${label}</div></div>`;
    }
    html += "</div>";
  }
  $("main").innerHTML = html || "<p class='meta'>Nothing matches.</p>";
  $("count").textContent = `${list.length} tiles · ${Object.keys(flags).length} flagged`;
}
function tabs() {
  $("tabs").innerHTML = ["All", ...GROUPS].map(g => `<button class="${g === group ? "on" : ""}" data-g="${g}">${g}</button>`).join("");
}
$("tabs").onclick = e => { if (e.target.dataset.g) { group = e.target.dataset.g; store("group", group); tabs(); render(); } };
for (const id of ["q","size","ground","show"]) $(id).oninput = () => { if (id !== "q") store(id, $(id).value); render(); };
$("main").onclick = e => {
  const c = e.target.closest(".cell"); if (!c) return;
  cur = data.find(x => x.key === decodeURIComponent(c.dataset.k));
  const f = flags[cur.key] || {};
  $("big").className = "big" + (cur.tall ? " tall" : "");
  $("big").innerHTML = (cur.tall ? `<div class="g">${groundImg()}</div>` : groundImg()) + `<img src="${tileURL(cur)}" alt="">`;
  $("big").style.background = $("ground").value === "black" ? "#000" : "";
  $("dn").textContent = cur.name; $("dm").textContent = [cur.variant, cur.custom ? "your art" : "Shockbolt"].filter(Boolean).join(" · ");
  $("kinds").innerHTML = KINDS.map(k => `<button class="${f.kind === k ? "on" : ""}">${k}</button>`).join("");
  $("note").value = f.note || ""; $("unflag").style.display = f.kind ? "" : "none";
  $("dlg").showModal();
};
$("kinds").onclick = e => { if (e.target.tagName === "BUTTON") { for (const b of $("kinds").children) b.classList.toggle("on", b === e.target); } };
async function send(body) {
  flags = await (await fetch("/api/gflag", {method: "POST", body: JSON.stringify(body)})).json();
  $("dlg").close(); render();
}
$("save").onclick = () => {
  const k = [...$("kinds").children].find(b => b.classList.contains("on"));
  send({key: cur.key, name: cur.name, group: cur.group, kind: k ? k.textContent : "Other", note: $("note").value});
};
$("unflag").onclick = () => send({key: cur.key, clear: true});
$("cancel").onclick = () => $("dlg").close();
(async () => {
  for (const id of ["size","ground","show"]) { const v = store(id); if (v) $(id).value = v; }
  group = store("group") || group;
  const u = new URLSearchParams(location.search);   // e.g. /gallery?q=titan&g=All
  if (u.get("q")) $("q").value = u.get("q");
  if (u.get("g")) group = u.get("g");
  [data, flags, floors] = await Promise.all(["/api/gallery", "/api/gflags", "/api/gfloors"].map(u => fetch(u).then(r => r.json())));
  tabs(); render();
})();
</script></body></html>
"""

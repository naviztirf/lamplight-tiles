"""Pick the best candidate for each tile, in the browser.

Usage: python3 review.py      then open http://localhost:8765

Shows each tile's candidates next to the current Shockbolt tile, plus any
from an older prompt (candidates/<slug>/v1/, labelled "old prompt").
Keys: 1-9 pick that candidate (copied to generated/<slug>.png) and move on;
R opens the redo box: click the problems you see (each adds a fix to the
prompt, phrased as what should be there) and/or type notes. Saving marks the
tile for redo: the next batch run makes fresh candidates with those fixes.
Your choices are kept in candidates/<slug>/FEEDBACK.json; the prompt text
the batch reads is written to NOTES.txt. Arrows move
between tiles. Everything is saved immediately.
"""
import csv
import json
import shutil
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

import gallery
import items
import tileset_map
from make_prompts import CLASSES, GRIPS

# Problems you can flag with one click. Each gives a label, the fix added to
# the prompt, and which tiles it applies to. FLUX draws whatever a prompt
# names, so every fix describes what should be there, never what shouldn't.
FIXES = [
    ("weapon-type", "Wrong weapon type", "players",
     "Holding exactly this and nothing else: {held}."),
    ("weapon-size", "Weapon size or proportions", "players",
     "The weapon is realistically sized and proportioned for the character's height."),
    ("weapon-hilts", "Extra hilts, handles or heads", "players",
     "The weapon is one single, simple, well-made object with exactly one grip."),
    ("weapon-malformed", "Weapon malformed", "players",
     "The weapon is cleanly drawn, straight and well crafted, gripped firmly in the hand."),
    ("grip", "Gripped in the wrong place", "players", "{grip}"),
    ("shield-arm", "Shield on the weapon arm", "shield",
     "The weapon is held in the right hand and the shield is strapped to the left forearm."),
    ("limbs", "Extra or missing limbs", "players",
     "Natural, correct anatomy with exactly two arms, two hands and two legs."),
    ("hands", "Malformed hands", "all",
     "Well-drawn hands with five fingers, gripping naturally."),
    ("look", "Wrong appearance", "players", "{look}"),
    ("beard", "Has a beard", "not-male", "A soft, smooth, youthful complexion like a young woman's."),
    ("childlike", "Looks like a child", "players",
     "A grown, middle-aged adult with a mature, weathered adult face, a thick neck, "
     "broad shoulders and adult head-to-body proportions."),
    ("cropped", "Cut off / not full figure", "players",
     "The entire figure from head to feet fits in the frame, with empty space all around."),
    ("cropped", "Cut off / not whole", "monsters",
     "Seen from far away: the whole creature is small in the centre of the picture, with wide empty "
     "space all around it, every part of it well inside the frame."),
    ("pose", "Awkward pose", "players",
     "Standing upright on both feet in a confident, balanced, ready-to-fight stance, facing the viewer."),
    ("pose", "Awkward pose", "monsters", "Alert and active, up and ready to attack."),
    ("alone", "Extra things in the picture", "monsters",
     "It is completely alone in the picture."),
    ("cropped", "Cut off / not whole", "items",
     "Shown whole and small in the middle of the frame, with wide empty space all around."),
    ("alone", "Extra things in the picture", "items",
     "A single object, completely alone in the picture."),
    ("item-wrong", "Wrong kind of object", "items",
     "It is clearly and unmistakably {name}."),
    ("item-malformed", "Malformed or melted", "items",
     "A cleanly drawn, well-crafted, solid object with crisp, straight edges."),
    ("item-dull", "Too dull / hard to read", "items",
     "Bold, clear shapes and rich, saturated colours, easy to recognise at a small size."),
    ("monster-anatomy", "Anatomy wrong for creature", "monsters",
     "Its body is built exactly as described, part for part, matching the description exactly."),
    ("background", "Busy background", "monsters", "The background is completely plain and empty, one single flat colour from edge to edge, with nothing at all behind or around the subject."),
    ("background", "Busy background", "players", "The background is completely plain and empty, one single flat colour from edge to edge, with nothing at all behind or around the subject."),
    ("background", "Busy background", "items", "The background is completely plain and empty, one single flat colour from edge to edge, with nothing at all behind or around the subject."),
    ("missing-weapon", "Missing weapon", "all",
     "Holding a weapon, gripped firmly in hand."),
    ("extra-weapons", "Extra weapons", "players",
     "Carrying exactly one weapon, held in the hand: {held}, and nothing else at the belt, hip or back."),
]
LOOKS = {
    "male": "Clearly a man, with a masculine face and build.",
    "female": "Clearly a woman, with a feminine face and figure.",
    "androgynous": "A gender-neutral, androgynous face and build, neither clearly a man nor a woman.",
}


def fixes_for(r, tile):
    """The flaggable problems for one tile, with prompt text filled in."""
    out = []
    for key, label, applies, text in FIXES:
        held = CLASSES[tile["cls"]][1] if tile else ""
        ok = {"all": r["kind"] != "item", "players": bool(tile), "monsters": r["kind"] == "monster", "items": r["kind"] == "item",
              "shield": "shield" in held,
              "not-male": bool(tile) and tile["look"] != "male"}[applies]
        if ok:
            out.append({"key": key, "label": label,
                        "text": text.format(held=held, look=LOOKS[tile["look"]] if tile else "",
                                            grip=GRIPS[tile["cls"]] if tile else "",
                                        name=r["name"].lower())})
    return out


def feedback(folder):
    """(issue keys, free notes) saved with a tile's redo."""
    fb = folder / "FEEDBACK.json"
    if fb.exists():
        data = json.loads(fb.read_text())
        return data.get("issues", []), data.get("notes", "")
    notes = folder / "NOTES.txt"   # notes written before FEEDBACK.json existed
    return [], notes.read_text().strip() if notes.exists() else ""

WORK = Path(__file__).resolve().parent
CANDIDATES = WORK / "candidates"
PICKED = WORK / "generated"
PORT = 8765
OLD = "v1"     # subfolder of candidates made with an earlier prompt


def candidate_path(slug, file):
    """Resolve a candidate name ('x.png' or 'v1/x.png') safely."""
    parts = Path(file).parts
    if len(parts) == 2 and parts[0] == OLD:
        return CANDIDATES / Path(slug).name / OLD / Path(parts[1]).name
    return CANDIDATES / Path(slug).name / Path(file).name


def trap_rows():
    """Traps (traps.csv) as picker rows; candidates are already cut out onto
    the floor, so they take the item fixes."""
    path = WORK / "traps.csv"
    if not path.exists():
        return []
    return [{"order": str(10000 + i), "slug": "trap-" + t["trap"].replace(" ", "_"),
             "name": "Trap: " + t["trap"], "kind": "item", "tall": "no",
             "subject": t["subject"]}
            for i, t in enumerate(csv.DictReader(path.open(encoding="utf-8")))]


def gf_rows():
    """Spell effects (gf.csv): a ball and a bolt per element."""
    path = WORK / "gf.csv"
    if not path.exists():
        return []
    out = []
    for i, g in enumerate(csv.DictReader(path.open(encoding="utf-8"))):
        for j, form in enumerate(("ball", "bolt")):
            out.append({"order": str(20000 + 2 * i + j), "slug": f"gf-{g['code'].lower()}-{form}",
                        "name": f"Spell: {g['name']} ({form})", "kind": "item", "tall": "no",
                        "subject": g["look"]})
    return out


def all_rows():
    yield from csv.DictReader((WORK / "prompts.csv").open(encoding="utf-8"))
    yield from trap_rows()
    yield from gf_rows()


def gf_positions():
    """Shockbolt cell of each spell effect (static = ball, 90 = bolt)."""
    out = {}
    prf = tileset_map.SHOCKBOLT / "graf-shb-dark.prf"
    for line in prf.read_text().splitlines():
        bits = line.split(":")
        if len(bits) == 5 and bits[0] == "GF" and bits[2] in ("static", "90"):
            form = "ball" if bits[2] == "static" else "bolt"
            codes = ["DEFAULT"] if bits[1] == "*" else [c.strip() for c in bits[1].split("|")]
            for c in codes:
                out[f"gf-{c.lower()}-{form}"] = (int(bits[4], 16) - 0x80, int(bits[3], 16) - 0x80)
    for form in ("ball", "bolt"):      # arrows have no art of their own: they use the default
        out.setdefault(f"gf-arrow-{form}", out.get(f"gf-default-{form}"))
    return out


def trap_positions():
    """Shockbolt cell of each trap, for the reference image."""
    out = {}
    prf = tileset_map.SHOCKBOLT / "graf-shb-dark.prf"
    for line in prf.read_text().splitlines():
        bits = line.split(":")
        if len(bits) == 5 and bits[0] == "trap" and bits[2] == "torch":
            out["trap-" + bits[1].replace(" ", "_")] = (int(bits[4], 16) - 0x80, int(bits[3], 16) - 0x80)
    return out


def rows():
    # Reference art shown beside each tile; androgynous tiles use the
    # masculine one, as they have no Shockbolt art of their own.
    pos = tileset_map.monster_positions()
    pos.update(items.item_positions())
    # Bags have no Shockbolt art: show its "unknown item" instead.
    pos.update({items.slug(f"item bag {n}"): (0x36, 0x09) for n in items.BAGS})
    pos.update({items.slug(f"item {t} {n}"): (0x36, 0x09) for n, (t, _) in items.NEW_ITEMS.items()})
    pos.update({t["slug"]: t.get("fallback", t["pos"])
                for t in tileset_map.player_tiles()})
    tiles = {t["slug"]: t for t in tileset_map.player_tiles()}
    out = []
    pos.update(trap_positions())
    pos.update(gf_positions())
    for r in all_rows():
        folder = CANDIDATES / r["slug"]
        cands = []
        if folder.exists():
            cands = sorted(p.name for p in folder.glob("*.png"))
            cands += sorted(f"{OLD}/{p.name}" for p in (folder / OLD).glob("*.png"))
        issues, notes = feedback(folder)
        held = folder / "weapons.json"
        col, row = pos.get(r["slug"], (0, 0))
        out.append({
            "order": int(r["order"]), "slug": r["slug"], "name": r["name"],
            "subject": r["subject"], "tall": r["tall"] == "yes",
            "col": col, "row": row, "candidates": cands,
            "picked": (PICKED / f"{r['slug']}.png").exists(),
            # Picked, but new candidates arrived after the pick (a redo you
            # asked for while keeping the old tile in the game)
            "fresh": (PICKED / f"{r['slug']}.png").exists() and any(
                p.stat().st_mtime > (PICKED / f"{r['slug']}.png").stat().st_mtime
                for p in folder.glob("*.png")),
            "redo": (folder / "REDO").exists(),
            "issues": issues, "notes": notes,
            "weapons": json.loads(held.read_text()) if held.exists() else {},
            "fixes": fixes_for(r, tiles.get(r["slug"])),
        })
    return out


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tile Review</title>
<style>
  :root { --bg:#1c1b1a; --panel:#2a2826; --text:#e8e4dc; --muted:#a39d92; --ok:#7fb069; --warn:#d0674f; }
  body { margin:0; background:var(--bg); color:var(--text); font:15px/1.4 -apple-system, system-ui, sans-serif; }
  header { display:flex; flex-wrap:wrap; gap:16px; align-items:center; padding:12px 16px; background:var(--panel); position:sticky; top:0; z-index:1; }
  header b { font-size:18px; }
  .muted { color:var(--muted); }
  select, button, textarea { background:#3a3734; color:var(--text); border:1px solid #555; border-radius:6px; padding:5px 10px; font:inherit; }
  button.primary { background:var(--warn); color:#111; border-color:var(--warn); }
  main { padding:16px; }
  .subject { max-width:1100px; color:var(--muted); margin:4px 0 8px; }
  .notes { max-width:1100px; margin:0 0 12px; }
  .notes span { color:var(--warn); }
  .row { display:flex; gap:12px; flex-wrap:wrap; align-items:flex-start; }
  .ref { width:128px; flex:none; }
  .ref div { width:128px; height:128px; background-repeat:no-repeat; background-color:#34302c; border-radius:6px; }
  .ref.tall div { height:256px; }
  figure { margin:0; flex:1 1 200px; max-width:300px; }
  figure img { width:100%; border-radius:6px; border:3px solid transparent; display:block; cursor:pointer; }
  figure.chosen img { border-color:var(--ok); }
  figure.old img { opacity:.85; }
  figcaption { text-align:center; color:var(--muted); margin-top:4px; }
  figcaption small { display:block; font-size:12px; }
  .tag { padding:2px 8px; border-radius:10px; font-size:13px; }
  .tag.ok { background:var(--ok); color:#111; } .tag.redo { background:var(--warn); color:#111; }
  .nav { display:flex; gap:8px; }
  .help { color:var(--muted); font-size:13px; margin-left:auto; }
  .empty { color:var(--muted); padding:40px 0; }
  #redoBox { display:none; max-width:1100px; margin:0 0 16px; padding:12px; background:var(--panel); border-radius:8px; }
  #redoBox.open { display:block; }
  #redoBox textarea { width:100%; box-sizing:border-box; min-height:64px; margin:6px 0; }
  #redoBox p { margin:0; color:var(--muted); font-size:13px; }
  .chips { display:flex; flex-wrap:wrap; gap:6px; margin:8px 0 10px; }
  .chips button { border-radius:14px; font-size:13px; padding:4px 12px; }
  .chips button[aria-pressed="true"] { background:var(--warn); border-color:var(--warn); color:#111; }
  #tally { margin-top:8px; }
  #redoBox p.warn { color:var(--warn); margin-top:6px; font-size:14px; }
</style></head>
<body>
<header>
  <b id="title">Loading…</b><span id="tags"></span>
  <span class="muted" id="pos"></span>
  <select id="filter" aria-label="Which tiles to show">
    <option value="todo">To review (incl. new options)</option>
    <option value="picked">Picked</option>
    <option value="redo">Marked redo</option>
    <option value="all">All with candidates</option>
  </select>
  <input id="search" type="search" placeholder="Find by name or #…  ( / )" aria-label="Find tiles by name or number"
         style="font:inherit; padding:4px 8px; width:15em; background:var(--bg,#222); color:inherit; border:1px solid #666; border-radius:4px">
  <span class="nav">
    <button id="prev" title="Previous tile (← key)">← Prev</button>
    <button id="next" title="Next tile, skipping this one (→ key)">Skip →</button>
    <button id="redo" title="Redo with notes (R key)">Redo…</button>
  </span>
  <span class="help">Click an image or press 1–9 to pick · keys: ← → R</span>
</header>
<main>
  <div id="redoBox">
    <b>Redo this tile.</b> <span class="muted">What's wrong? Click all that apply:</span>
    <div class="chips" id="chips"></div>
    <label for="notes">Anything else (optional):</label>
    <textarea id="notes"></textarea>
    <p>Describe what you want to see, e.g. “holding a short mace with a round iron head”.
       Naming the wrong thing (“not a halberd”) tends to make the model draw it.
       Enter saves · Shift+Enter new line · Esc cancels</p>
    <p id="negWarn" class="warn" hidden></p>
    <p id="tally"></p>
    <div style="margin-top:8px"><button class="primary" id="saveRedo">Redo with these notes</button>
    <button id="cancelRedo">Cancel</button></div>
  </div>
  <div id="tile"></div>
</main>
<script>
let all = [], list = [], i = 0;
const $ = id => document.getElementById(id);
const esc = s => s.replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));

async function load(keepSlug) {
  all = await (await fetch("/api/rows")).json();
  applyFilter(keepSlug);
}
function applyFilter(keepSlug) {
  const f = $("filter").value;
  // Every word must appear in the name, slug or "#order" (e.g. "snake", "grass snake", "#57").
  const words = $("search").value.toLowerCase().split(/\s+/).filter(Boolean);
  list = all.filter(r => r.candidates.length && (
    f === "all" || (f === "picked" && r.picked) || (f === "redo" && r.redo) ||
    (f === "todo" && (!r.picked || r.fresh) && !r.redo)) &&
    words.every(w => `#${r.order} ${r.name} ${r.slug}`.toLowerCase().includes(w)));
  const k = keepSlug ? list.findIndex(r => r.slug === keepSlug) : -1;
  i = k >= 0 ? k : Math.min(i, Math.max(0, list.length - 1));
  show();
}
function show() {
  closeRedo();
  const r = list[i];
  if (!r) {
    $("title").textContent = "Nothing here";
    $("tags").innerHTML = ""; $("pos").textContent = "";
    $("tile").innerHTML = $("search").value.trim()
      ? '<p class="empty">No tiles match in this view. Try the “All with candidates” filter, or fewer words.</p>'
      : '<p class="empty">No tiles in this view. Run the batch, or pick another filter.</p>';
    return;
  }
  $("title").textContent = `#${r.order}  ${r.name}`;
  $("tags").innerHTML = (r.picked ? '<span class="tag ok">picked</span> ' : "") +
                        (r.redo ? '<span class="tag redo">redo</span>' : "");
  $("pos").textContent = `${i + 1} of ${list.length}`;
  const top = r.tall ? (r.row - 1) * 64 : r.row * 64;
  const ref = `<div class="ref${r.tall ? " tall" : ""}"><div style="background-image:url(/shockbolt.png);
      background-size:${128 * 128}px auto; background-position:-${r.col * 128}px -${top * 2}px"></div>
      <figcaption>Shockbolt</figcaption></div>`;
  const figs = r.candidates.map((c, n) => {
    const old = c.startsWith("v1/");
    return `<figure data-file="${esc(c)}" class="${old ? "old" : ""}">
      <img src="/candidates/${r.slug}/${c}" alt="Candidate ${n + 1} for ${esc(r.name)}">
      <figcaption>${n + 1}${old ? " · old prompt" : ""}${(r.weapons[c] || []).map(w =>
        `<small>${esc(w)}</small>`).join("")}</figcaption></figure>`;
  }).join("");
  const flagged = r.fixes.filter(f => r.issues.includes(f.key)).map(f => f.label);
  const said = [...flagged, r.notes].filter(Boolean).join(" · ");
  const notes = said ? `<p class="notes"><span>Flagged:</span> ${esc(said)}</p>` : "";
  // [sword] etc. become a different weapon for each candidate.
  const subject = esc(r.subject).replace(/\[(\w+)\]/g, "<i>a $1 (varies per candidate)</i>");
  $("tile").innerHTML = `<p class="subject">${subject}</p>${notes}<div class="row">${ref}${figs}</div>`;
  document.querySelectorAll("figure img").forEach((img, n) => img.onclick = () => pick(n));
  if (r.picked) markChosen(r);
}
async function markChosen(r) {
  const chosen = await (await fetch(`/api/chosen/${r.slug}`)).json();
  document.querySelectorAll("figure").forEach(f =>
    f.classList.toggle("chosen", f.dataset.file === chosen.file));
}
async function post(path, body) {
  await fetch(path, {method: "POST", body: JSON.stringify(body)});
}
async function pick(n) {
  const r = list[i]; if (!r || n >= r.candidates.length) return;
  await post("/api/pick", {slug: r.slug, file: r.candidates[n]});
  next(r);
}
function openRedo() {
  const r = list[i]; if (!r) return;
  $("notes").value = r.notes;
  $("chips").innerHTML = r.fixes.map(f =>
    `<button type="button" data-key="${f.key}" title="${esc(f.text)}"
      aria-pressed="${r.issues.includes(f.key)}">${esc(f.label)}</button>`).join("");
  $("chips").querySelectorAll("button").forEach(b => b.onclick = () =>
    b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") !== "true"));
  const counts = {};
  all.forEach(t => t.issues.forEach(k => counts[k] = (counts[k] || 0) + 1));
  const labels = Object.fromEntries(all.flatMap(t => t.fixes).map(f => [f.key, f.label]));
  const top = Object.entries(counts).sort((a, b) => b[1] - a[1]).slice(0, 6);
  $("tally").textContent = top.length ? "Most flagged so far: " +
    top.map(([k, n]) => `${labels[k]} ×${n}`).join(", ") : "";
  checkNegatives();
  $("redoBox").classList.add("open");
  $("notes").focus();
}
function closeRedo() { $("redoBox").classList.remove("open"); }
async function saveRedo() {
  const r = list[i]; if (!r) return;
  const issues = [...$("chips").querySelectorAll('button[aria-pressed="true"]')]
    .map(b => b.dataset.key);
  await post("/api/redo", {slug: r.slug, issues, notes: $("notes").value});
  closeRedo();
  next(r);
}
async function next(r) {
  const f = $("filter").value;
  await load(f === "all" || f === "picked" ? r.slug : null);
  if (f === "all" || f === "picked") { i = Math.min(i + 1, list.length - 1); show(); }
}
function move(d) { i = Math.max(0, Math.min(i + d, list.length - 1)); show(); }
// Blur after choosing so arrow keys move between tiles, not filters.
$("filter").onchange = () => { i = 0; applyFilter(); $("filter").blur(); };
$("search").oninput = () => { i = 0; applyFilter(); };
// Enter/Esc leave the box so the number and arrow keys work on the results.
$("search").onkeydown = e => {
  if (e.key === "Enter") { e.preventDefault(); $("search").blur(); }
  else if (e.key === "Escape") { $("search").value = ""; i = 0; applyFilter(); $("search").blur(); }
  e.stopPropagation();
};
$("prev").onclick = () => move(-1);
$("next").onclick = () => move(1);
$("redo").onclick = openRedo;
$("saveRedo").onclick = saveRedo;
$("cancelRedo").onclick = closeRedo;
// FLUX draws every thing a prompt names, even after "no" or "-less".
function checkNegatives() {
  const words = [...new Set(($("notes").value.match(
    /\b(no|not|non|without|never|nothing|none)\b|\b\w{3,}less\b/gi) || []))];
  $("negWarn").hidden = !words.length;
  $("negWarn").textContent = words.length ? `Careful: “${words.join("”, “")}” — the model tends ` +
    "to draw whatever is named, even negated. Describe what should be there instead " +
    "(e.g. “bare back and shoulders under a cloak” rather than “wingless”)." : "";
}
$("notes").oninput = checkNegatives;
$("notes").onkeydown = e => {
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); saveRedo(); }
  else if (e.key === "Escape") closeRedo();
  e.stopPropagation();
};
document.onkeydown = e => {
  if (e.target.tagName === "TEXTAREA" || e.target.tagName === "SELECT") return;
  if (e.key === "/") { e.preventDefault(); $("search").focus(); $("search").select(); return; }
  if (e.key >= "1" && e.key <= "9") pick(+e.key - 1);
  else if (e.key === "r" || e.key === "R") { e.preventDefault(); openRedo(); }
  else if (e.key === "ArrowRight") { e.preventDefault(); move(1); }
  else if (e.key === "ArrowLeft") { e.preventDefault(); move(-1); }
};
load();
</script>
</body></html>
"""


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else body.encode()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def send_file(self, path):
        if not path.is_file():
            return self.send_error(404)
        self.send(path.read_bytes(), "image/png")

    def do_GET(self):
        path = unquote(self.path.split("?")[0])
        if path == "/":
            return self.send(PAGE, "text/html; charset=utf-8")
        if path == "/gallery":
            return self.send(gallery.PAGE, "text/html; charset=utf-8")
        if path == "/api/gallery":
            return self.send(json.dumps(gallery.entries()))
        if path == "/api/gflags":
            return self.send(json.dumps(gallery.load_flags()))
        if path == "/api/gfloors":
            return self.send(json.dumps(gallery.floors()))
        if path.startswith("/gtile/"):
            _, _, attr, char = path.split("/")
            return self.send(gallery.tile_png(int(attr), int(char.split(".")[0])), "image/png")
        if path == "/api/rows":
            return self.send(json.dumps(rows()))
        if path.startswith("/api/chosen/"):
            marker = CANDIDATES / Path(path).name / "PICKED"
            return self.send(json.dumps({"file": marker.read_text().strip()
                                         if marker.exists() else None}))
        if path == "/shockbolt.png":
            return self.send_file(tileset_map.SHOCKBOLT / "64x64.png")
        if path.startswith("/candidates/"):
            _, _, slug, name = path.split("/", 3)
            return self.send_file(candidate_path(slug, name))
        self.send_error(404)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/api/gflag":
            return self.send(json.dumps(gallery.save_flag(body)))
        slug = Path(body["slug"]).name
        folder = CANDIDATES / slug
        if self.path == "/api/pick":
            PICKED.mkdir(exist_ok=True)
            shutil.copy(candidate_path(slug, body["file"]), PICKED / f"{slug}.png")
            (folder / "PICKED").write_text(body["file"])
            (folder / "REDO").unlink(missing_ok=True)
        elif self.path == "/api/redo":
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "REDO").touch()
            tile = {t["slug"]: t for t in tileset_map.player_tiles()}.get(slug)
            # The fixes depend on the row's kind and name (players, monsters, items).
            row = next((r for r in all_rows()
                        if r["slug"] == slug), {"slug": slug, "kind": "", "name": ""})
            texts = {f["key"]: f["text"] for f in fixes_for(row, tile)}
            issues = [k for k in body.get("issues", []) if k in texts]
            notes = body.get("notes", "").strip()
            (folder / "FEEDBACK.json").write_text(json.dumps({"issues": issues, "notes": notes}))
            # With "Wrong weapon" or "Missing weapon" ticked, the comment names the
            # weapon: it replaces the tile's own weapon (WEAPON.txt, read by the
            # batch) instead of being added alongside it.
            weapon_file = folder / "WEAPON.txt"
            if notes and ({"weapon-type", "missing-weapon"} & set(issues)):
                weapon_file.write_text(notes + "\n")
                issues_text = [texts[k] for k in issues if k not in ("weapon-type", "missing-weapon")]
                issues_text.append(f"Holding exactly one weapon, {notes}, gripped firmly in hand; "
                                   "it is the only weapon the figure carries.")
                prompt = " ".join(issues_text)
            else:
                weapon_file.unlink(missing_ok=True)
                prompt = " ".join([texts[k] for k in issues] + ([notes] if notes else []))
            if prompt:
                (folder / "NOTES.txt").write_text(prompt + "\n")
            else:
                (folder / "NOTES.txt").unlink(missing_ok=True)
            (folder / "PICKED").unlink(missing_ok=True)
            (PICKED / f"{slug}.png").unlink(missing_ok=True)
        else:
            return self.send_error(404)
        self.send("{}")


if __name__ == "__main__":
    print(f"Tile review running at http://localhost:{PORT}  (Ctrl-C to stop)")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()

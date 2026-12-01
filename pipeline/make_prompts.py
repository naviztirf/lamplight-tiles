"""Write custom-tiles/prompts.csv: one row per tile to generate.

Usage: python3 make_prompts.py [--force]

Rows are the 132 player tiles (11 races x 6 classes x 2 genders, the ones
Shockbolt has art for) followed by every monster, shallowest first. The
"subject" column is the per-creature part of the prompt; batch_drawthings.py
adds the shared style from style.txt. Edit subjects freely, but note that
running this again with --force overwrites your edits.
"""
import csv
import re
import sys
import unicodedata
from pathlib import Path

import families
from monster_looks import MONSTER_LOOKS

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "custom-tiles"
MONSTERS = ROOT / "lib" / "gamedata" / "monster.txt"
SHOCKBOLT = ROOT / "lib" / "tiles" / "shockbolt"
OUT = WORK / "prompts.csv"

TALL_ROWS = range(27, 32)   # Shockbolt's double-height rows
SQUARE = (768, 768)
PORTRAIT = (512, 1024)

# What each monster base is, in words an image model understands.
BASES = {
    "ancient dragon": "an enormous ancient dragon, a great wyrm with folded wings",
    "ainu": "a Maia, a godlike angelic spirit in noble humanoid form, radiant and powerful",
    "ant": "a giant ant",
    "bat": "a bat with half-folded leathery wings",
    "bird": "a bird of prey with half-folded wings",
    "canine": "a dog or wolf-like canine standing on four legs",
    "centipede": "a giant segmented centipede",
    "creeping coins": "a heap of animated coins with tiny legs and teeth, a living treasure pile",
    "dragon": "a dragon with scaled hide and wings",
    "dragon fly": "a giant dragonfly with shimmering wings",
    "eye": "a disembodied giant eye hovering in the air with no body",
    "elemental": "an elemental being formed entirely of its element",
    "feline": "a large cat on four legs",
    "ghost": "a translucent ghostly spirit drifting in the air",
    "giant": "a giant, a huge muscular humanoid",
    "golem": "a golem, an animated humanoid construct",
    "humanoid": "a hobbit, elf or dwarf",
    "hybrid": "a monstrous hybrid creature combining several animals",
    "hydra": "a many-headed hydra serpent",
    "icky thing": "a small slimy blob-like creature",
    "insect": "a giant insect",
    "jelly": "a large quivering gelatinous jelly blob on the floor",
    "killer beetle": "a giant armoured beetle with heavy mandibles",
    "kobold": "a kobold, a small dog-headed humanoid",
    "lich": "a lich, an undead skeletal sorcerer in tattered robes",
    "lurker": "a lurker, a flat creature camouflaged as a patch of stone dungeon floor",
    "major demon": "a huge fearsome demon",
    "mimic": "a mimic, a monster disguised as an ordinary object, with hidden teeth and eyes",
    "minor demon": "a demon",
    "mold": "a stationary mold, a fungal growth on the ground",
    "mushroom": "a giant mushroom",
    "naga": "a naga, a creature with a humanoid upper body and a huge serpent's tail",
    "ogre": "an ogre, a huge brutish humanoid",
    "orc": "an orc warrior",
    "person": "a human",
    "quadruped": "a large four-legged beast",
    "quylthulg": "a quylthulg, a pulsating fleshy mass with no limbs, surrounded by arcane energy",
    "reptile": "a reptile or amphibian",
    "rodent": "a rodent",
    "skeleton": "an animated skeleton",
    "snake": "a large snake",
    "spider": "a giant spider, scorpion or tick",
    "townsfolk": "a townsperson of a medieval fantasy village",
    "tree": "a living tree, an ent or huorn with a face in its bark",
    "troll": "a troll, a huge hulking humanoid with thick hide",
    "vampire": "a vampire, a pale undead aristocrat",
    "vortex": "a whirling vortex, a spinning funnel of raw energy with no body",
    "worm": "a writhing mass of worms",
    "wraith": "a wraith or wight, a shadowy undead figure in tattered armour",
    "xorn": "a xorn, a stony creature with many arms around a central mouth",
    "yeek": "a yeek, a small weak furry humanoid",
    "yeti": "a yeti, a shaggy white-furred ape-like beast",
    "zephyr hound": "a hound, a lean dog-like beast that hunts in packs",
    "zombie": "a zombie or mummy, a rotting undead corpse",
    "Morgoth": "Morgoth, the dark lord, a colossal figure in black armour",
}


# Some bases cover several kinds of creature ("hobbit, elf or dwarf"), and
# FLUX blends every kind it is given. These pick one kind per monster, by
# name: a list of (words in the lower-cased name, phrase), first match wins.
# A base with no match gets the phrase after None, or none at all.
KINDS = {
    "humanoid": [
        (("sméagol",), "a gaunt, pale, hairless creature with huge eyes, once a hobbit"),
        (("hobbit", "maggot"), "a hobbit"),
        (("elf", "maeglin", "fëanorian", "eöl"), "an elf"),
        (("father christmas",), "a jolly, stout old man with a white beard"),
        (("mind flayer",), "a tall humanoid with an octopus-like head and face tentacles"),
        (None, "a dwarf"),
    ],
    "reptile": [
        (("frog",), "a giant frog"),
        (("salamander",), "a salamander"),
        (("lizard",), "a lizard"),
        (("basilisk",), "a basilisk, a monstrous reptile"),
        (None, "a colossal reptilian beast"),
    ],
    "spider": [
        (("scorpion",), "a giant scorpion"),
        (("tick",), "a giant tick"),
        (None, "a giant spider"),
    ],
    "canine": [
        (("dog", "grip", "fang"), "a dog standing on four legs"),
        (("huan",), "a gigantic wolfhound standing on four legs"),
        (("hellhound",), "a hound standing on four legs"),
        (None, "a wolf standing on four legs"),
    ],
    "zombie": [
        (("mummi",), "a mummy, a bandage-wrapped undead corpse"),
        (("ghoul", "ghast"), "a ghoul, a gaunt undead flesh-eater"),
        (None, "a zombie, a rotting undead corpse"),
    ],
    "wraith": [
        (("wight",), "a wight, a shadowy undead figure in tattered armour"),
        (("uvatha", "adunaphel", "akhorahil", "ren the", "ji indur", "dwar,",
          "hoarmurath", "khamûl", "witch-king"),
         "a Ringwraith, a shadowy undead figure in black robes and a crown"),
        (None, "a wraith, a shadowy undead figure in tattered armour"),
    ],
    "tree": [
        ((" ent",), "an ent, a living tree-giant with a face in its bark"),
        (None, "a living tree with a face in its bark"),
    ],
    "eye": [
        (("beholder", "omarax", "spectator", "gauth"),
         "a floating orb-shaped monster with one great central eye, a fanged mouth and eyestalks"),
        (None, "a single giant eyeball floating alone, a round orb with a large iris"),
    ],
    "hybrid": [
        (("chimaera", "gorgimaera"), "a monstrous hybrid creature combining several animals"),
        (None, None),   # harpy, griffon, minotaur...: the name says it
    ],
}


def base_phrase(name, base):
    if base not in KINDS:
        return BASES.get(base, base)
    lower = " " + name.lower()
    for words, phrase in KINDS[base]:
        if words is None or any(w in lower for w in words):
            return phrase

# Bases with arms and legs, which get a hint against extra limbs.
HUMANOIDS = {
    "ainu", "giant", "golem", "humanoid", "kobold", "lich", "ogre", "orc",
    "person", "skeleton", "townsfolk", "troll", "vampire", "wraith", "yeek",
    "yeti", "zombie", "Morgoth", "minor demon", "major demon",
}

# Bases where the in-game colour says something about the creature.
COLOUR_MATTERS = {
    "ant", "centipede", "dragon", "dragon fly", "elemental", "eye",
    "icky thing", "jelly", "killer beetle", "mold", "mushroom", "snake",
    "spider", "vortex", "worm", "zephyr hound", "creeping coins", "insect",
}

COLOURS = {
    "d": "black", "w": "white", "s": "slate grey", "o": "orange", "r": "red",
    "g": "green", "b": "blue", "u": "brown", "D": "dark grey",
    "W": "light grey", "P": "light purple", "y": "yellow", "R": "light red",
    "G": "light green", "B": "light blue", "U": "light brown", "p": "purple",
    "v": "violet", "t": "teal", "m": "mud brown", "Y": "pale yellow",
    "i": "magenta pink", "T": "light teal", "V": "light violet",
    "I": "light pink", "M": "mustard yellow", "z": "blue-grey",
    "Z": "bright light blue",
}
COLOUR_WORDS = re.compile(
    r"\b(black|white|grey|gray|red|green|blue|yellow|orange|brown|purple|"
    r"violet|pink|gold|golden|silver|bronze|copper|crimson|pale|dark)\b", re.I)

# Creatures that would vanish against a white background.
LIGHT_SUBJECT = re.compile(r"\b(white|ghost|ice|snow|frost|silver|pale|cloud)\b", re.I)

RACES = {
    # (man, woman, androgynous). Prompts start "A man"/"A woman", which
    # FLUX heeds far more than "male"/"female"; only men get beards.
    "Human": ("human man", "human woman", "human"),
    "Half-Elf": ("half-elven man with slightly pointed ears",
                 "half-elven woman with slightly pointed ears",
                 "half-elf with slightly pointed ears"),
    "Elf": ("elven man with long hair, pointed ears and fine features",
            "elven woman with long hair, pointed ears and fine features",
            "elf with long hair, pointed ears and fine features"),
    # No "small" or "half the height": alone in the frame there is nothing to
    # compare with, and FLUX drew small as young (children, even babies).
    "Hobbit": ("hobbit man, a stout, middle-aged halfling with a round belly, a broad, "
               "mature adult face with rosy cheeks and long sideburns, curly brown hair "
               "and large bare hairy feet",
               "hobbit woman, a plump, sturdy, middle-aged halfling with a broad, mature "
               "adult face, rosy cheeks, curly hair pinned up and large bare hairy feet",
               "hobbit, a stout, sturdy, middle-aged halfling with a broad, mature adult "
               "face, rosy cheeks, curly hair and large bare hairy feet"),
    "Gnome": ("gnome man, small and slight, with warm tan to walnut-brown skin, a prominent nose, bright turquoise eyes shining with curiosity and excitement, a broad, lively smile, and wild, fair flaxen hair sticking out in every direction; a youthful-looking grown adult with a smooth, unlined face and adult proportions, with a neatly trimmed short beard styled into a small forked point",
              "gnome woman, small and slight, with warm tan to walnut-brown skin, a prominent nose, bright turquoise eyes shining with curiosity and excitement, a broad, lively smile, and wild, fair flaxen hair sticking out in every direction; a youthful-looking grown adult with a smooth, unlined face and adult proportions",
              "gnome, small and slight, with warm tan to walnut-brown skin, a prominent nose, bright turquoise eyes shining with curiosity and excitement, a broad, lively smile, and wild, fair flaxen hair sticking out in every direction; a youthful-looking grown adult with a smooth, unlined face and adult proportions"),
    # "Dwarf"/"dwarven" always drew a beard, so only men are called dwarves.
    "Dwarf": ("dwarf man, short and broad with a long braided beard",
              "short, stocky, muscular, broad-shouldered adult woman with long braided "
              "hair and a pretty face with a smooth, bare, clean-shaven chin and cheeks",
              "short, stocky, muscular, broad-shouldered adult with braided hair "
              "and a smooth, bare, clean-shaven chin and cheeks"),
    "Half-Orc": ("half-orc man with greenish-grey skin and small tusks",
                 "half-orc woman with greenish-grey skin and small tusks",
                 "half-orc with greenish-grey skin and small tusks"),
    # "Troll" always drew a beard too, so only men are called half-trolls.
    "Half-Troll": ("half-troll man, huge and hulking with thick grey-green hide",
                   "huge, hulking, heavily muscular adult woman with thick grey-green hide, a heavy "
                   "brow, a broad flat nose, long coarse dark hair and a smooth, bare, clean-shaven chin and cheeks",
                   "huge, hulking, heavily muscular adult with thick grey-green hide, a heavy brow, "
                   "a broad flat nose, coarse dark hair and a smooth, bare, clean-shaven chin and cheeks"),
    "Dunadan": ("Dunadan man, tall and noble with grey eyes and dark hair",
                "Dunadan woman, tall and noble with grey eyes and dark hair",
                "Dunadan, tall and noble with grey eyes and dark hair"),
    "High-Elf": ("High-Elf man, tall and luminous with an otherworldly radiance",
                 "High-Elf woman, tall and luminous with an otherworldly radiance",
                 "High-Elf, tall and luminous with an otherworldly radiance"),
    "Kobold": ("male kobold, a small dog-headed humanoid",
               "female kobold, a small slender dog-headed humanoid",
               "kobold, a small dog-headed humanoid"),
}
# Per appearance: (slug word, display name, how the prompt opens, pronoun,
# wear/hold verb ending, object pronoun, extra description).
APPEARANCES = (
    ("male", "Masculine", "{a} {who}", "He", "s", "him", ""),
    ("female", "Feminine", "{a} {who}", "She", "s", "her",
     " Clearly feminine face and figure, with a smooth, bare, clean-shaven chin and cheeks."),
    ("androgynous", "Non-binary", "An androgynous {who}", "They", "", "them",
     " Androgynous, gender-neutral face and figure, neither clearly masculine "
     "nor feminine, with a smooth, bare, clean-shaven chin and cheeks."),
)
# (outfit, the one thing held). One plainly described weapon per class:
# listing several items made FLUX merge them (maces became halberds). Say
# what the item is, never what it isn't: "no spearhead" drew spears.
# Held items name a weapon type in [brackets]. The batch swaps each one for
# a variant from WEAPONS, a different one for each candidate of a tile, so
# the candidates show a range of weapons to choose from. Each variant is a
# single object: listing several items makes FLUX merge them.
CLASSES = {
    "Warrior": ("battle-worn chain mail armour",
                "[sword], held by its hilt in the right hand, and [shield] strapped to the left forearm"),
    "Mage": ("long hooded robes", "[staff], one hand wrapped around its shaft"),
    "Priest": ("simple priestly vestments with a holy symbol pendant on the chest",
               "[blunt], held by the lower end of its handle"),
    "Rogue": ("dark leather armour and a hooded cloak",
              "[dagger], held by its handle with the blade pointing forward"),
    "Ranger": ("a green travelling cloak and a leather quiver slung on the back",
               "[bow] upright at the side in the left hand, its lower tip resting near the foot "
               "like a tall walking staff. The bow is shaped like a tall, thin letter D: one "
               "smooth, gently curved wooden stave and one straight thin string running from "
               "tip to tip"),
    "Paladin": ("shining plate armour with a holy emblem on the breastplate",
                "[blade], held by its hilt"),
}

# Where the hands go, for the review app's "Gripped in the wrong place" fix.
# FLUX often grabs blades, bowstrings or weapon heads instead.
GRIPS = {
    "Warrior": "The right hand wraps around the sword's hilt below the crossguard, "
               "and the shield is strapped to the left forearm.",
    "Mage": "One hand wraps around the wooden shaft of the staff at chest height.",
    "Priest": "The hand wraps around the bottom of the weapon's handle, well below its head.",
    "Rogue": "The hand wraps around the dagger's handle, behind the guard.",
    "Ranger": "The left hand holds the bow upright at the side by its middle, like a walking staff; the right hand hangs relaxed.",
    "Paladin": "The hands wrap around the sword's hilt below the crossguard.",
}

# Each variant gives a concrete size and shape: FLUX handles "a blade the
# length of a forearm" far better than a bare name like "falchion" or "kris",
# and without a size it tends to make weapons huge. Keep a list's length and
# order unchanged if you can, so existing tiles keep their variant numbering.
ONE_HANDED_SWORDS = [
    "a straight steel longsword with a simple cross-shaped hilt, its blade as long as an arm",
    "a rapier with a thin, needle-like blade as long as an arm and a swept-hilt guard curving around the hand",
    "a shortsword with a broad straight blade the length of a forearm",
    "a katana: a slightly curved single-edged sword with a long wrapped grip, a small round guard, and a blade as long as an arm",
    "a scimitar: a curved sword whose blade widens toward the tip, as long as an arm",
    "a broadsword with a wide crossguard and a straight blade as long as an arm",
    "a leaf-shaped bronze sword, its blade the length of a forearm",
    "a falchion: a short, wide, curved single-edged sword, its blade the length of a forearm",
]

GEM_COLOURS = ["red", "green", "blue", "amber-yellow", "violet", "white", "orange", "black"]

WEAPONS = {
    "staff": [
        "a gnarled wooden wizard's staff as tall as its bearer, topped with a glowing crystal",
        "a wizard's staff as tall as its bearer, its top twisting into gnarled, root-like branches",
        "a dark wooden staff as tall as its bearer, topped with a clear {gem} gemstone held in carved claws",
        "a carved wooden staff as tall as its bearer, topped with a Celtic knotwork ring",
        "a plain straight wooden staff as tall as its bearer, with no ornament, shod with iron at both ends",
        "a smooth pale bone-white staff as tall as its bearer, carved with glowing runes and rounded at both ends",
        "a dark ironwood staff as tall as its bearer, with a shepherd's crook at the top",
        "a silver-capped staff as tall as its bearer, topped with a crescent moon",
    ],
    "sword": ONE_HANDED_SWORDS,
    "blade": ONE_HANDED_SWORDS + [
        "a greatsword held in both hands, its straight blade reaching from the ground to the bearer's chest",
        "a bastard sword with a long two-handed grip and a straight blade as long as an arm",
    ],
    "shield": [
        "a round wooden shield with an iron boss, as wide as the bearer's torso",
        "a kite-shaped steel shield covering from shoulder to knee",
        "a heater shield painted with a simple heraldic device, covering the torso",
        "a small round steel buckler the size of a dinner plate",
        "a rectangular wooden shield bound with iron, covering from shoulder to knee",
    ],
    "bow": [
        "a plain wooden longbow",
        "a dark yew longbow",
        "a pale ash longbow",
        "a reddish-brown wooden longbow with a leather-wrapped grip",
    ],
    "dagger": [
        "a small dagger with a straight double-edged blade the length of a hand",
        "a small curved knife with a blade the length of a hand",
        "a stiletto with a thin, spike-like blade the length of a hand",
        "a parrying dagger with a wide guard and a blade the length of a forearm",
        "a kris: a small dagger with a wavy, snake-like blade the length of a hand",
        "a short sword with a blade the length of a forearm",
    ],
    # Not a weapon, but varied per candidate the same way.
    "naga_top": [
        "wearing a fitted scale-mail top",
        "her bare chest smooth and covered in fine scales matching her tail",
    ],
    "blunt": [
        "a war club as long as an arm, with one heavy spiked iron ball at the top",
        "a flanged mace: one head of upright steel fins on a shaft as long as a forearm",
        "a war hammer: one small square hammer head on a straight shaft as long as an arm",
        "a morning star: one spiked iron ball on a shaft as long as an arm",
        "a heavy wooden cudgel as long as an arm, bound with iron bands",
        "a plain iron mace with one round head on a shaft as long as an arm",
    ],
}


def weapon_variants(text, slug, index):
    """Replace each [type] in text with the variant for candidate number
    index of this tile. Returns (text, list of variants used)."""
    import random
    import zlib
    used = []

    def choose(m):
        # Each tile gets its own fixed shuffle, so its candidates walk
        # through every variant before repeating, in a mixed-up order.
        options = list(WEAPONS[m.group(1)])
        random.Random(zlib.crc32(f"{slug}:{m.group(1)}".encode())).shuffle(options)
        gem = GEM_COLOURS[(zlib.crc32(slug.encode()) + index) % len(GEM_COLOURS)]
        used.append(options[index % len(options)].format(gem=gem))
        return used[-1]
    return re.sub(r"\[(\w+)\]", choose, text), used

FIELDS = ["order", "slug", "name", "kind", "depth", "base", "tall",
          "width", "height", "background", "subject"]


def slug(name):
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")


def tall_slugs():
    tall = set()
    text = (SHOCKBOLT / "graf-shb-dark.prf").read_text(encoding="utf-8")
    for m in re.finditer(r"^monster:(.+):0x([0-9A-Fa-f]{2}):0x[0-9A-Fa-f]{2}", text, re.M):
        if int(m.group(2), 16) - 0x80 in TALL_ROWS:
            tall.add(slug(m.group(1)))
    return tall


def read_monsters():
    monsters, cur = [], None
    for line in MONSTERS.read_text(encoding="utf-8").splitlines():
        key, _, val = line.partition(":")
        if key == "name":
            cur = {"name": val.strip(), "desc": [], "flags": set()}
            monsters.append(cur)
        elif cur is None:
            continue
        elif key in ("base", "color", "depth"):
            cur[key] = val.strip()
        elif key == "desc":
            cur["desc"].append(val)
        elif key == "flags":
            cur["flags"].update(f.strip() for f in val.split("|"))
    return monsters


def short_desc(lines, limit=320):
    text = re.sub(r"\s+", " ", "".join(lines)).strip()
    sentences = re.split(r"(?<=[.!?])\s+", text)
    out = ""
    for s in sentences:
        if out and len(out) + len(s) > limit:
            break
        out = f"{out} {s}".strip()
    return out


# Humans all opened with the same plain "man in a cloak" and came out
# alike, so each gets its own look first (from the game text and Tolkien),
# followed by the plain-human wording that keeps FLUX off orcs and demons.
HUMAN_LOOKS = {
    'Wormtongue, Agent of Saruman':
        "a pale, thin, hunched man with lank, greasy black hair, heavy-lidded eyes "
        "and a sly sneer, in a dark blue fur-trimmed robe, rubbing his hands together",
    'Brodda, the Easterling':
        "a burly, mean-faced man with a shaved head and a thick black moustache, in "
        "expensive, ornamental armour, holding a curved blade",
    'Ulfast, Son of Ulfang':
        "a short, stocky, swarthy young man with black braided hair and a short black "
        "beard, in a coat of bronze scale mail, holding a curved sword",
    'Ulwarth, Son of Ulfang':
        "a short, stocky man with black skin and a forked black beard, in expensive "
        "clothes of green and gold, a gold headband on his brow, holding an ornate "
        "sword",
    'Ulfang the Black':
        "a short, swarthy, grizzled old warlord with a long grey-streaked black "
        "beard, dressed all in black armour and a black cloak, a silver sword held at "
        "his side",
    'Uldor the Accursed':
        "a lean, cunning man with a narrow face, a thin black beard, glowing blue "
        "eyes and a glowering sneer, in long black robes",
    'Lorgan, Chief of the Easterlings':
        "a towering, massively muscular warlord with a shaved head, a braided black "
        "beard and ritual scars, in spiked plate armour and a purple cloak, holding a "
        "huge two-handed sword",
    'Sangahyando of Umbar':
        "a tall man with a hooked nose and a trimmed black beard, in robes of vivid "
        "bright blue and green with Asian-inspired patterns, a dagger gripped by the "
        "hilt",
    'Angamaitë of Umbar':
        "a tall, sleek man with black skin and a scarred, clean-shaven face, in "
        "silver and black armour, holding a short sword",
    'Castamir the Usurper':
        "a tall, proud, handsome man with dark hair and a silver circlet on his brow, "
        "in rich violet and silver robes over mail, holding a long sword",
    'Gorlim, Betrayer of Barahir':
        "a gaunt, haggard, broken man with sunken eyes, unkempt grey hair and a "
        "ragged beard, in the torn, filthy remains of armour, slumped and hollow-eyed",
    'Harowen the Black Hand':
        "a slim, agile thief in close-fitting black hooded leathers, his face half "
        "hidden by a black mask, crouching, a thin dagger in one black-gloved hand",
    'Ar-Pharazôn the Golden':
        "a tall, proud, magnificent king in gleaming golden armour, a tall golden "
        "crown and a golden cloak, with long dark hair and a short beard, holding a "
        "golden sceptre",
    'The Mouth of Sauron':
        "a tall, gaunt sorcerer in long black robes and a black helm that covers his "
        "whole face except a wide grinning mouth of rotten teeth, holding a black "
        "staff",
    'Beorn, the Shape-Changer':
        "a huge, burly, broad-shouldered man with a great black beard and thick black "
        "hair, in a coarse wool tunic, holding a great woodsman's axe, with the look "
        "of a bear about him",
    'filthy street urchin':
        "a scrawny, barefoot youth with a dirt-smeared face, matted hair and ragged "
        "grey clothes too big for him",
    'blubbering idiot':
        "a soft, round-faced, balding man with tears and snot running down his "
        "blotchy face, mouth open in a wail, in a stained white nightshirt",
    'boil-covered wretch':
        "a hunched, ugly man whose face and bare arms are covered in angry red boils, "
        "with a few wisps of hair, in a filthy green smock",
    'village idiot':
        "a gangly, grinning young man with a gap-toothed smile, crossed eyes and a "
        "tuft of straw-coloured hair, drooling, in a patched light green tunic",
    'pitiful-looking beggar':
        "a stooped, bony old man with a long unkempt grey beard and sad eyes, in "
        "tattered brown rags, holding out a wooden bowl",
    'mangy-looking leper':
        "a hooded man wrapped in grubby brown bandages and a tattered cloak, his face "
        "blotched and scabbed, ringing a small bell",
    'squint-eyed rogue':
        "a wiry, unshaven man with one eye squinted shut, a crooked grin and a "
        "battered blue felt hat, in a worn leather vest, a knife in his belt",
    'singing, happy drunk':
        "a red-nosed, pot-bellied man with a big bushy beard, mouth wide open in "
        "song, swaying, a frothing tankard raised high, in a yellow shirt",
    'aimless-looking merchant':
        "a plump, foppish merchant with a curled moustache, in a fancy orange doublet "
        "and feathered cap, heavy rings on his fingers and a fat jingling purse",
    'mean-looking mercenary':
        "a lean, hard-faced sellsword with a scarred cheek and stubble, in a red-dyed "
        "leather jerkin and chain shirt, holding a broadsword",
    'battle-scarred veteran':
        "a grizzled old soldier with a grey crew cut, a missing ear and many scars, "
        "in dented blue-painted plate armour, holding a sword",
    'soldier':
        "a young, tough recruit with a clean-shaven square jaw, in a simple brown "
        "gambeson and an iron kettle helm, holding a spear",
    'cutpurse':
        "a skinny, shifty young man with darting eyes and a pointed chin, in a dark "
        "blue hooded cloak, a small knife hidden in his hand",
    'acolyte':
        "a young, gangly novice priest with a shaved tonsure, tangled up in oversized "
        "green robes that drag on the floor, clutching a holy book",
    'apprentice':
        "a young, freckled wizard's apprentice with messy red hair, in red robes too "
        "big for him, dropping vials and scrolls from his overstuffed satchel",
    'scout':
        "a lean, agile young hunter with short sandy hair, in pale grey leathers and "
        "a hooded cloak, a short bow in hand, relaxed and alert",
    'gallant':
        "a dashing young knight with golden curls, in shining white enamelled armour "
        "with a holy sun symbol on the chest, holding a longsword",
    'tamer':
        "a cheerful, sun-browned woodsman with a bushy brown beard, in a yellow "
        "tunic, a hawk perched on his leather-gloved arm",
    'ruffian':
        "a hulking, brutish thug with a broken nose, a shaved head and grey stubble, "
        "in a sleeveless grey jerkin, holding a heavy club",
    'witch':
        "a gaunt old woman with a hooked nose, long stringy grey hair and a pointed "
        "black hat, in tattered black robes, a gnarled stick in her hand",
    'drúadan mage':
        "a short, stocky Drúadan man with stumpy legs, a broad flat face and a thin "
        "wispy beard, in rough red robes painted with white tribal markings, holding "
        "a carved wooden staff",
    'priest':
        "a calm, middle-aged priest with a neat grey beard, in long green vestments "
        "embroidered with gold, holding a holy symbol on a chain",
    'warrior':
        "a broad-shouldered fighter with a short brown beard, in brown leather armour "
        "reinforced with steel plates, holding a battle axe",
    'illusionist':
        "a slender, smirking young man with a pointed black goatee, in shimmering "
        "pink and violet robes, conjuring a swirl of coloured light",
    'druid':
        "an old, weather-beaten man with a long white beard woven with leaves, in a "
        "yellow-brown woollen robe, holding an oak staff with mistletoe",
    'rogue':
        "a cocky young thief with a ponytail and a sly smile, in a dark blue leather "
        "jerkin and a tattered cloak, holding a knife",
    'blackguard':
        "a hulking warrior in heavy, spiked black plate armour with a horned helm and "
        "a dark grey cloak, holding a huge black flail",
    'ranger':
        "a weathered, bearded woodsman in a pale grey hooded cloak over green "
        "leathers, in a relaxed pose, a short bow held by his side",
    'paladin':
        "a stern, square-jawed knight with short dark hair, in white plate armour "
        "with a red holy symbol, holding a warhammer and a shield",
    'Easterling champion':
        "a scarred, swarthy, heavily built man with a long braided black beard and a "
        "topknot, in bronze scale armour, holding a big axe",
    'brigand':
        "a broad, swaggering bandit with a black bandana, an eye patch and a thick "
        "black beard, in a dark blue coat, holding a curved sword",
    'necromancer':
        "a gaunt, hollow-cheeked man with a shaved head and sunken eyes, in wizard's "
        "robes of vivid purple, green and blue with Egyptian-inspired patterns, "
        "holding a staff topped with a skull",
    'black knight':
        "a tall knight in smooth, gleaming black plate armour with a closed visor, a "
        "black cloak and a black kite shield, holding a longsword",
    'mage':
        "a wizard with a long brown beard and an enormous, tall, pointed red hat, in "
        "flowing red robes covered in stars, holding a staff",
    'southron assassin':
        "a lean, dark-skinned man of Harad, wrapped in black cloth from head to toe "
        "so only his eyes show, holding a curved dagger",
    'drúadan druid':
        "a short, stocky, barrel-chested Drúadan man with a broad flat face, deep-set "
        "eyes and a sparse beard, in rough green-brown hides painted with white "
        "swirls, holding a gnarled staff wound with ivy",
    'mystic':
        "a lean, shaven-headed martial artist with calm eyes, in tight-fitting "
        "leather and gold armour, poised to strike with an open hand like a karate "
        "master",
    'master thief':
        "a slim, handsome thief with a thin moustache and a confident smirk, in fine "
        "dark blue leathers and a short cape, twirling a dagger",
    'dúnadan of Angmar':
        "a tall, grim, grey-eyed man with long dark hair and a cold, noble face, in "
        "dark purple robes over black mail, holding a black staff",
    'demonologist':
        "a twisted, hunched man with a pale face and bloodshot eyes, in robes of deep "
        "crimson covered in occult symbols, holding a smoking book",
    'death knight':
        "a tall figure in ancient, rusted black armour with a tattered black cloak, "
        "red eyes glowing through the slit of its helm, a black longsword held by its "
        "side",
    'southron archer':
        "a dark-skinned man of Harad in black and red robes and a turban, drawing a "
        "longbow, a quiver of red-feathered arrows on his back",
    'enchantress':
        "a striking woman with long flame-red hair and a cold smile, in a flowing "
        "light red gown with a golden dragon pendant, holding a wand",
    'sorcerer':
        "a wiry, intense man with a pointed grey beard and wild eyes, in light red "
        "robes, his hands blurred with crackling spell energy",
    'patriarch':
        "an imposing elderly high priest with a long white beard and a tall mitre, in "
        "rich light green and gold robes, holding a jewelled crosier",
    'ranger chieftain':
        "a tall, grey-haired, noble-looking ranger with a short grey beard, in a "
        "weathered pale grey cloak and leathers, a great longbow in hand",
    'berserker':
        "a huge, bare-chested, roaring warrior with wild red hair and a braided "
        "beard, covered in war paint, in a bearskin cloak, holding a huge axe",
    'lord of Carn Dûm':
        "a tall, cruel priest with a pale shaven face, dressed all in black with a "
        "pink-purple sash, holding a black spiked mace",
    'master mystic':
        "a lean, middle-aged martial artist with a long black topknot and a thin "
        "moustache, barefoot, in orange and brown robes, in a poised fighting stance",
    'grand master mystic':
        "an old, serene martial arts master with a long flowing white beard and a "
        "bald head, barefoot, in plain orange robes, in a perfect fighting stance",
}


# Druj (and the demilich) are one floating body part, not a skeleton: they get
# their own base so no "two arms and two legs" or head-to-toe framing is added.
DISEMBODIED = {"hand druj", "eye druj", "skull druj", "demilich"}


# The drolem is a golem shaped like a dragon, so it is framed as a dragon.
BASE_OVERRIDE = {"drolem": "dragon"}


def monster_base(m):
    if m["name"] in DISEMBODIED:
        return "druj"
    return BASE_OVERRIDE.get(m["name"], m.get("base", ""))


def monster_subject(m):
    name, base = m["name"], monster_base(m)
    female = "FEMALE" in m["flags"]
    if base == "hydra":
        return families.hydra(name, COLOURS.get(m.get("color", "")))
    if base == "eye" and families.beholder(name, ""):
        return families.beholder(name, COLOURS.get(m.get("color", "")))
    if base in ("person", "townsfolk"):
        # Lead with the plain human noun: FLUX weighs the start of a prompt
        # most, and names like "boil-covered wretch" otherwise read as goblins.
        # Unfamiliar epic names and villainous descriptions otherwise pull
        # FLUX toward orcs and demons (pointed ears, wings), so spell out an
        # ordinary human body before the name.
        pron = "her" if female else "his"
        dress = ("plain, worn clothes" if base == "townsfolk"
                 else f"a plain cloak hanging down {pron} back")
        plain = "an ordinary mortal human" if base == "townsfolk" else "a mortal human"
        if name in HUMAN_LOOKS:
            parts = [f"A {'woman' if female else 'man'}: {HUMAN_LOOKS[name]}. "
                     f"{plain[0].upper() + plain[1:]} with a natural human face and "
                     f"small rounded human ears. "
                     f"This is {name if 'UNIQUE' in m['flags'] else 'the ' + name}"]
        else:
            parts = [f"A {'woman' if female else 'man'}, {plain} with a "
                     f"natural human face, small rounded human ears and {dress}. "
                     f"This is {name if 'UNIQUE' in m['flags'] else 'the ' + name}"]
        if base == "townsfolk":
            parts.append("a villager of a medieval fantasy town")
    elif name in MONSTER_LOOKS:
        # A look of its own, so family members (above all uniques) differ.
        parts = [MONSTER_LOOKS[name] + ". This is "
                 + (name if "UNIQUE" in m["flags"] else "the " + name)]
    elif families.describe(name, base):
        # The family's anatomy text goes first and replaces the base phrase.
        the = name if "UNIQUE" in m["flags"] else "the " + name
        parts = [families.describe(name, base) + " This is " + the]
        if "UNIQUE" in m["flags"]:
            parts.append("a unique named character")
    else:
        parts = [name]
        if "UNIQUE" in m["flags"]:
            parts.append("a unique named character")
        if female:
            parts.append("female")
        phrase = base_phrase(name, base)
        if phrase:
            parts.append(phrase)
    desc = short_desc(m["desc"])
    if (base in COLOUR_MATTERS and not families.describe(name, base)
            and name not in MONSTER_LOOKS
            and not COLOUR_WORDS.search(name + " " + desc)):
        colour = COLOURS.get(m.get("color", ""))
        if colour:
            parts.append(f"{colour} coloured")
    subject = ", ".join(parts) + "."
    if desc:
        subject += " " + desc
    if base in HUMANOIDS:
        subject += " Anatomically correct, exactly two arms and two legs."
    return subject


def background_for(name, base, colour):
    if colour in ("w", "W", "Y") or base == "ghost" or LIGHT_SUBJECT.search(name):
        return "black"
    return "white"


def main():
    if OUT.exists() and "--force" not in sys.argv:
        sys.exit(f"{OUT} exists; rerun with --force to overwrite (loses edits).")

    rows = []
    for race, looks in RACES.items():
        for cls, (outfit, held) in CLASSES.items():
            for who, (word, label, opening, they, s, them, face) in zip(looks, APPEARANCES):
                if race == "Kobold":
                    face = ""
                rows.append({
                    "slug": slug(f"player {race} {cls} {word}"),
                    "name": f"{label} {race} {cls}",
                    "kind": "player", "depth": "", "base": "player", "tall": "no",
                    "width": SQUARE[0], "height": SQUARE[1], "background": "white",
                    "subject": f"{opening.format(a='An' if who[0] in 'aeiouAEIOU' else 'A', who=who)}, "
                               f"a {cls.lower()} adventurer.{face} "
                               f"{they} wear{s} {outfit} and hold{s} "
                               f"{held.format(them=them)}. "
                               "Anatomically correct, exactly two arms and two legs.",
                })

    tall = tall_slugs()
    monsters = [m for m in read_monsters() if m.get("base") != "player"]
    monsters.sort(key=lambda m: (int(m.get("depth", 0)), m["name"].lower()))
    for m in monsters:
        s = slug(m["name"])
        is_tall = s in tall
        size = PORTRAIT if is_tall else SQUARE
        rows.append({
            "slug": s, "name": m["name"], "kind": "monster",
            "depth": m.get("depth", ""), "base": monster_base(m),
            "tall": "yes" if is_tall else "no",
            "width": size[0], "height": size[1],
            "background": background_for(m["name"], m.get("base"), m.get("color")),
            "subject": monster_subject(m),
        })

    # Items last so player and monster numbers stay put; bags first among
    # them so they come off the batch before the rest.
    from items import item_tiles
    PALE = ("white", "clear", "ivory", "pearl", "bone", "silver", "alabaster",
            "platinum", "mithril", "aluminium", "chromium", "tin", "zinc", "ethereal")
    its = item_tiles()
    its.sort(key=lambda t: not t.get("new"))
    for t in its:
        pale = any(w in (t["name"] + " " + t["subject"]).lower() for w in PALE)
        rows.append({
            "slug": t["slug"], "name": t["name"], "kind": "item", "depth": "",
            "base": t["tval"], "tall": "no", "width": SQUARE[0], "height": SQUARE[1],
            "background": "black" if pale else "white", "subject": t["subject"],
        })

    for i, row in enumerate(rows, 1):
        row["order"] = i
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written to {OUT}")


if __name__ == "__main__":
    main()

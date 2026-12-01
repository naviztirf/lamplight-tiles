"""Item tiles: Shockbolt's object and flavour cells, plus the bags we added.

Shared by make_prompts.py (prompt rows), build_128.py (sheet and prf) and
review.py (positions).  Each tile is a dict with slug, name, tval, pos
(column, row) and subject (the FLUX description).

Flavours are the looks of unidentified potions, rings, wands and so on;
several flavours can share one Shockbolt cell, so there is one tile per
cell, named after the first flavour drawn there.

Bags are new (src/obj-bag.c) and have no Shockbolt art: they get cells in
EXTRA_ROW after the non-binary player tiles, and build_128.py writes the
object: lines that point at them.
"""
import re
import zlib

from tileset_map import EXTRA_ROW, ROOT, SHOCKBOLT, player_tiles, slug

OBJ = re.compile(r"^object:([^:]+):(.+?):0x([0-9A-Fa-f]{2}):0x([0-9A-Fa-f]{2})")
FLV = re.compile(r"^flavor:(\d+):0x([0-9A-Fa-f]{2}):0x([0-9A-Fa-f]{2})")

BAGS = {
    "Small Leather Pouch": "A small brown leather pouch with a buckled flap and a belt loop.",
    "Leather Sack": "A sturdy brown leather sack, closed with a drawstring at the top.",
    "Belt Pack": "A large brown leather belt pack, the kind worn at the hip: one broad, deep, boxy leather pouch with a big buckled flap over the top, two smaller buckled pockets on its front, and a wide leather belt with an iron buckle threaded through loops on its back. Just the belt pack, nothing else.",
    "Bag of Holding": "A plain-looking grey cloth bag tied shut, glowing faintly with "
                      "violet magic and covered in tiny silver runes.",
}

# Objects in the game with no Shockbolt cell at all: tval and subject.
# They go in EXTRA_ROW after the bags.
NEW_ITEMS = {
    "Knight's Shield": ("shield",
        "A single large heater-shaped knight's shield of bright, polished steel, "
        "its face painted deep blue with one broad white diagonal stripe, "
        "a heavy steel rim around its edge, seen from the front."),
}

SEALS = ["red", "blue", "green", "black", "gold", "purple"]
BOOKS = {
    'magic book': "a wizard's spellbook with silver runes and silver corners", 'prayer book': 'a holy book with gold corners and a gold holy symbol in the middle of the cover',
    'nature book': "a druid's book with a pattern of leaves and vines tooled into the cover", 'shadow book': "a necromancer's tome with red sigils and iron clasps", 'other book': 'an ancient book',
}
# Each book its own cover colour; the realm keeps its decoration.
BOOK_COLOURS = {
    'Magic for Beginners': 'deep blue',
    'Conjurings and Tricks': 'emerald green',
    'Incantations and Illusions': 'royal purple',
    'Sorcery and Evocations': 'crimson red',
    'Resistances of Scarabtarices': 'burnt orange',
    "Raal's Tome of Destruction": 'scarlet red',
    "Mordenkainen's Escapes": 'sky blue',
    "Tenser's Transformations": 'teal',
    "Kelek's Grimoire of Power": 'black',
    'First Spells': 'sky blue',
    'Attacks and Knowledge': 'deep blue',
    'Magical Defences': 'slate grey',
    'Arcane Control': 'dark violet',
    "Wizard's Tome of Power": 'midnight black',
    "Novice's Handbook": 'white',
    'Beginners Handbook': 'cream',
    'Words of Wisdom': 'pale sky blue',
    'Chants and Blessings': 'light gold',
    'Exorcism and Dispelling': 'silver-grey',
    'Ethereal Openings': 'pale lavender',
    'Godly Insights': 'royal blue',
    'Purifications and Healing': 'pale green',
    'Holy Infusions': 'warm amber',
    'Wrath of God': 'deep crimson',
    'Cleansing Power': 'ivory white',
    'Healing and Sanctuary': 'soft sea green',
    'Battle Blessings': 'bright scarlet',
    'Wrath of the Valar': 'deep royal purple',
    'Lesser Charms': 'moss green',
    'Gifts of Nature': 'light spring green',
    'Creature Dominion': 'tan brown',
    'Nature Craft': 'deep forest green',
    'Wild Forces': 'storm grey',
    'Into the Shadows': 'black',
    'Dark Rituals': 'dark blood red',
    'Fear and Torment': 'deep plum purple',
    'Deadly Powers': 'charcoal grey',
    'Corruption of Spirit': 'sickly dark green',
}
BOOK = 'A single closed, medium-sized book lying flat with its front cover facing up, seen from above at a three-quarter angle, the same as a book resting on a table: its cover almost square, a little taller than it is wide, and a moderately thick block of pages, about a fifth as thick as the cover is wide. It is bound in {colour} leather: {style}, its cover {colour}.'
PLAIN_RING_BAND = ('A single plain finger ring: a simple, smooth, fairly wide band made entirely of bright, shining white silver, with no stone, no gem, no setting and no engraving. It stands upright on its edge, seen from the front and slightly above at a three-quarter angle, so the round band shows clearly as an open loop. No hand, no finger, no shadow and no reflection: it floats in empty space.')

SPECIAL = {
    "Ring": "A single plain gold finger ring.",
    "Band": PLAIN_RING_BAND,
    "Ring of Fire": "A single gold finger ring set with a glowing red ruby, like a burning ember.",
    "Ring of Adamant": "A single heavy finger ring of dark green-black adamant set with a white diamond.",
    "Ring of Firmament": "A single silver finger ring set with a deep blue sapphire full of tiny stars.",
    "Ring of Power": "A single plain gold ring glowing with fiery runes, the One Ring.",
    "Amulet": "A single simple silver amulet pendant on a thin chain.",
    "Pendant": "A single gold pendant set with a small gem, on a thin chain.",
    "Necklace": "A single gold necklace set with a row of small gems.",
    "Elfstone": "A single clear green elfstone set in a silver brooch shaped like an eagle.",
    "Jewel": "A single radiant white gemstone glowing with inner light, on a gold chain.",
    "Wooden Torch": "A plain, ancient, unlit torch lying diagonally, seen from above: a rough wooden stick, its bare end at the lower left. Around the upper right end of the stick, strips of torn, oil-soaked cloth are wound round and round into a thick bundle: flat, ragged strips of old linen with frayed edges, dark and greasy with oil, like a bandage, not rope and not cord. The torch is not lit: no flame, no fire, no glow and no smoke. Nothing sticks out of the top of the bundle. Just one torch, nothing else.",
    "Lantern": "A single brass lantern with glass sides and a lit candle glowing inside.",
    "Phial": "A small crystal phial glowing with bright white starlight.",
    "Star": "A many-pointed white star-shaped jewel glowing with brilliant light.",
    "Arkenstone": "A large round white gemstone shining with many-coloured light, the Arkenstone.",
    "Sling": "A shepherd's sling laid out flat, seen from directly above, running diagonally across the whole picture from the lower left corner to the upper right corner: in the middle a small oval leather pouch holding one round grey stone, and from each end of the pouch one very long, thin braided leather cord, each cord as long as an arm and many times longer than the pouch, running out in opposite directions so the whole sling makes one long, straight line with the small pouch at its centre. One cord ends in a small loop, the other in a knot. Just one sling, nothing else.",
    "Light Crossbow": "A single medieval light crossbow lying flat, seen from directly above, pointing straight up the picture: a straight, plain wooden tiller, a simple squared beam of dark wood, with a small iron trigger lever underneath near its lower end, and at its top, front end one short curved steel bow fixed crosswise like the top bar of a letter T, its string pulled straight back from both bow tips to a catch on the middle of the tiller, making a triangle. An old hand-made medieval weapon of wood, iron and cord, like those of the Hundred Years' War.",
    "Heavy Crossbow": "A single medieval heavy siege crossbow lying flat, seen from directly above, pointing straight up the picture: a long, thick, straight wooden tiller, a plain squared beam of dark wood bound with iron bands, with a simple iron winding crank at its lower end, and at its top, front end one big, thick curved steel bow fixed crosswise like the top bar of a letter T, wider than the tiller is long, its thick cord pulled straight back from both bow tips to a catch on the middle of the tiller, making a triangle. An old hand-made medieval weapon of wood, iron and cord, like those of the Hundred Years' War.",
    "Rounded Pebble": "A small heap of smooth round grey pebbles.",
    "Shovel": "A single iron shovel with a long wooden handle, lying diagonally.",
    "Pick": "A single iron pickaxe with a wooden handle, lying diagonally.",
    "Mattock": "A single heavy iron mattock with a wooden handle, lying diagonally.",
    "Robe": "A single plain cloth robe laid out flat, seen from the front.",
    "Hard Biscuit": "A few hard, round, pale brown ship's biscuits.",
    "Apple": "A single shiny red apple.",
    "Handful of Dried Fruits": "A small handful of dried fruits: raisins, apricots and figs.",
    "Slime Mold": "A small wobbling lump of green slime mould.",
    "Ration of Food": "A traveller's food ration: a small loaf of bread and a wedge of cheese wrapped in cloth.",
    "Scrap of Flesh": "A ragged scrap of raw red meat.",
    "Slice of Meat": "A thick slice of roast meat.",
    "Honey-cake": "A small round golden honey cake.",
    "Piece of Elvish Waybread": "A thin square of elvish waybread wrapped in a green leaf.",
    "Swig of Orcish Liquor": "A crude dark clay bottle of murky orcish liquor.",
    "Draught of the Ents": "A wooden bowl of clear, faintly glowing green water.",
    "Flask of Whisky": "A small glass flask of amber whisky with a cork stopper.",
    "Pint of Fine Wine": "A pewter tankard of red wine.",
    "Sip of Miruvor": "A small crystal vial of clear, golden cordial.",
}
# Weapons: the per-tval templates drew a generic long sword, mace or axe
# every time, so each weapon gets its own shape.
WEAPONS = {
    'Dagger': "A single dagger: a short, pointed, double-edged blade about a hand's span long, a small crossguard and a short leather-wrapped grip, lying diagonally.",
    'Main Gauche': 'A single main gauche parrying dagger: a short, stout blade with a large, curved, shell-shaped steel hand guard covering the grip, lying diagonally.',
    'Rapier': 'A single rapier: a very long, very thin, needle-pointed blade with an elaborate swept hilt of curving steel rings around the grip, lying diagonally.',
    'Short Sword': 'A single short sword: a short, broad, straight double-edged blade like a Roman gladius, with a simple round pommel, lying diagonally.',
    'Cutlass': "A single pirate's cutlass lying flat, seen from directly above, diagonally across the picture with its hilt at the lower left and its tip at the upper right: a short, broad, single-edged steel blade with a gentle curve along its whole length, and a big solid brass bowl-shaped hand guard that wraps around the whole grip and the fist, like a shell, from the blade to the pommel. Just one sword, nothing else.",
    'Tulwar': 'A single tulwar: an Indian sabre with a broad, strongly curved blade, a short hilt and a flat disc-shaped pommel, lying diagonally.',
    'Scimitar': "A single scimitar lying flat, seen from directly above, diagonally across the picture with its hilt at the lower left and its tip at the upper right: a strongly curved, single-edged steel blade that bends in one smooth curve like a crescent moon or a banana, narrow at the hilt and widening toward the end before sweeping back to a sharp point, with a small crossguard with curled ends and a short grip. The blade is clearly curved, not straight. Just one sword, nothing else.",
    'Long Sword': 'A single long sword: a long, straight, double-edged knightly blade with a cross-shaped guard and a one-handed grip, lying diagonally.',
    'Broad Sword': 'A single broadsword: a straight, very wide, heavy double-edged blade with a steel basket hilt enclosing the grip, lying diagonally.',
    'Bastard Sword': 'A single bastard sword: a long, straight, double-edged blade with a long hand-and-a-half grip and a pear-shaped pommel, lying diagonally.',
    'Katana': 'A single katana: a Japanese sword with a slender, gently curved single-edged blade, a small round guard and a long grip wrapped in a diamond pattern of cord, lying diagonally.',
    'Zweihander': "A single enormous zweihander, a two-handed greatsword, lying flat, seen from directly above, diagonally across the picture with its pommel at the lower left and its point at the upper right: a very long, straight, double-edged steel blade; above the crossguard the first part of the blade is wrapped in leather, with two small curved prongs sticking out sideways from it; a very wide straight crossguard; and a very long leather grip, so the hilt alone is a quarter of the sword's length. Just one sword, nothing else.",
    "Executioner's Sword": "A single executioner's sword lying flat, seen from directly above, running diagonally across the whole picture from the lower left corner to the upper right corner, with its hilt at the lower left: a very long, broad, straight steel blade shaped like a long rectangle, as wide as a hand all the way along and about seven times as long as it is wide, with its end cut off square and flat like a butcher's cleaver, a small round hole near the square end, a plain straight crossguard and a long two-handed grip. A big, heavy two-handed sword. Just one sword, nothing else.",
    'Blade of Chaos': 'A single long sword lying flat, seen from directly above, diagonally across the picture with its hilt at the lower left and its point at the upper right: a black hilt with a jagged crossguard and a long black blade with wavy, rippling edges like a flame, crackling with swirling multicoloured chaotic energy. Only one sword, not crossed with another. Just one sword, nothing else.',
    'Whip': "A single bullwhip lying flat, seen from directly above: a short, stiff, leather-wrapped handle at the lower left, and from it one long, braided brown leather lash laid out in a loose, gently winding line across the picture, getting thinner and thinner along its length until it ends at the upper right in a thin, frayed tip of loose leather strands. The whole lash and its thin end are clearly visible, not coiled up. Just one weapon, nothing else.",
    'Ball-and-Chain': "A single ball-and-chain weapon lying flat, seen from directly above: a short wooden handle at the lower left, and from its top end a very long iron chain, about five feet long, many times longer than the handle, lying in a loose, winding S-curve across the picture, and at the far end of the chain at the upper right one heavy, smooth, round iron ball. Just one weapon, nothing else.",
    'Morning Star': 'A single morning star: a wooden haft topped with a heavy iron ball covered in long sharp spikes, lying diagonally.',
    'Flail': "A single flail lying flat, seen from directly above, diagonally across the picture: a straight wooden handle as long as a forearm, its lower end at the lower left plain and bare with a leather-wrapped grip and nothing attached to it. From the upper end of the handle only, one short length of iron chain leads to a small spiked iron ball at the upper right. Exactly one handle, one chain and one ball. Just one weapon, nothing else.",
    'Two-Handed Great Flail': "A single great flail lying flat, seen from directly above, diagonally across the picture: a long, thick, straight two-handed wooden pole, its lower end at the lower left plain and bare with a leather-wrapped grip and nothing attached to it. From the upper end of the pole only, one heavy iron chain leads to one large spiked iron ball at the upper right. Exactly one pole, one chain and one ball. Just one weapon, nothing else.",
    'Mace': 'A single mace: a short iron handle topped with a heavy flanged iron head of upright metal fins, lying diagonally.',
    'Lead-Filled Mace': 'A single mace lying flat, seen from directly above, diagonally across the picture with its handle at the lower left and its head at the upper right: a straight wooden shaft as long as an arm, ending in one round, ball-shaped head of dull grey lead the size of a fist, smooth and heavy, like a ball on a stick. No hammer face, no blade. Just one weapon, nothing else.',
    'Quarterstaff': 'A single quarterstaff: a long, plain, straight wooden pole with iron-capped ends, lying diagonally.',
    'Throwing Hammer': "A single small, well-balanced war hammer for throwing, lying flat, seen from directly above, diagonally across the picture with its handle at the lower left and its head at the upper right: a short, plain wooden handle the length of a forearm, wrapped with leather at the grip, and across its top end a small, heavy, solid iron head shaped like a short block, with a flat round striking face on both ends, both ends the same. A soldier's weapon, not a carpenter's tool: no claw. Just one weapon, nothing else.",
    'War Hammer': "A single medieval knight's war hammer lying flat, seen from directly above, diagonally across the picture with its handle at the lower left and its head at the upper right: a straight wooden haft as long as an arm with a leather-wrapped grip and steel strips along its top, and across its top end a small steel head: on one side a short, square hammer face with a toothed striking surface, on the other side a short, straight, pointed spike, and on top a short spike pointing straight on. The head is small and compact, much smaller than a pickaxe head. Just one weapon, nothing else.",
    'Maul': "A single maul, a heavy two-handed war hammer, lying flat, seen from directly above, running diagonally across the whole picture with its handle at the lower left and its head at the upper right: a very long, straight wooden haft, three feet long, with a leather-wrapped grip at its lower end, and across its top end a heavy, blocky rectangular iron head with two flat striking faces, set at a right angle to the haft like a letter T. The haft is about four times as long as the head is wide. Just one weapon, nothing else.",
    'Great Hammer': 'A single great hammer: a huge two-handed war hammer with a long iron-banded haft and an enormous squared iron head, lying diagonally.',
    'Mace of Disruption': 'A single mace of disruption: a heavy flanged mace with a head of shining silver and gold, glowing with holy white light, lying diagonally.',
    'Spear': 'A single spear lying flat, seen from directly above, diagonally across the picture with its butt at the lower left and its point at the upper right: a long, straight wooden shaft, much longer than a man is tall, ending in a narrow, leaf-shaped iron spearhead the length of a hand. Just one weapon, nothing else.',
    'Awl-Pike': 'A single awl pike: a long wooden shaft topped with a very long, thin, square steel spike above a round disc guard, lying diagonally.',
    'Trident': 'A single trident: a long shaft topped with three straight, barbed iron prongs, lying diagonally.',
    'Halberd': 'A single halberd: a long wooden shaft topped with a spear point, a broad axe blade on one side and a hook on the other, lying diagonally.',
    'Pike': "A single very long infantry spear, a pikeman's pole weapon from a medieval army, lying flat, seen from directly above, running diagonally across the whole picture from the lower left corner to the upper right corner: one extremely long, thin, straight wooden pole, three times the height of a man, with a small leaf-shaped steel spearhead at the upper right end. A weapon made only of wood and steel. Just one weapon, nothing else.",
    'Throwing Axe': 'A single throwing axe: a small, light one-handed axe with a short handle and a small curved head, lying diagonally.',
    'Beaked Axe': 'A single beaked axe: a long-hafted axe with a broad blade on one side and a curved, beak-like spike on the other, lying diagonally.',
    'Broad Axe': 'A single broad axe: a one-handed axe with a very wide, flat blade with a long straight cutting edge, lying diagonally.',
    'Battle Axe': 'A single labrys, a double-headed battle axe, lying flat, seen from directly above, diagonally across the picture with its handle at the lower left and its head at the upper right: a straight wooden haft as long as an arm, and at its top end two identical wide, curved, crescent-shaped steel blades, one on each side of the haft, facing away from each other, like butterfly wings. Just one weapon, nothing else.',
    'Lochaber Axe': 'A single Lochaber axe: a long Scottish pole with a long, cleaver-like axe blade and a small hook at the tip, lying diagonally.',
    'Great Axe': 'A single huge labrys, a double-headed great axe, lying flat, seen from directly above, diagonally across the picture with its handle at the lower left and its head at the upper right: a long, thick two-handed wooden haft, and at its top end two identical enormous, curved, crescent-shaped steel blades, one on each side of the haft, facing away from each other. Just one weapon, nothing else.',
    'Scythe': "A single farmer's scythe lying flat, seen from directly above, diagonally across the picture with its handle running from the lower left toward the upper right: a long, slightly curved wooden handle with two small wooden hand grips, and at its top end one long, thin, curved steel blade sticking out to one side only, at a right angle to the handle, curving like a crescent moon. Nothing on the other side. Just one weapon, nothing else.",
    'Glaive': "A single glaive, a medieval polearm, lying flat, seen from directly above, running diagonally across the whole picture from the lower left corner to the upper right corner: a very long, straight wooden pole, taller than a man, and fixed on its upper right end one big, broad, single-edged steel blade as long as a forearm, like a large machete or cleaver, its back straight and its edge curving out to the point. The pole is four times as long as the blade. Just one weapon, nothing else.",
    'Lance': "A single knight's lance: a very long, tapering wooden lance with a large cone-shaped hand guard and a small steel tip, lying diagonally.",
    'Scythe of Slicing': 'A single great scythe lying flat, seen from directly above, diagonally across the picture with its handle running from the lower left toward the upper right: a long, dark wooden handle with two small hand grips, and at its top end one long, gleaming, curved steel blade sticking out to one side only, at a right angle to the handle, curving like a crescent moon, its edge glowing faintly blue. Nothing on the other side. Just one weapon, nothing else.',
    'Lucerne Hammer': 'A single lucerne hammer, a polearm, lying flat, seen from directly above, diagonally across the picture with its butt at the lower left and its head at the upper right: a long, straight wooden pole, and on its end a steel head with a long straight spike pointing out from the end of the pole, a small hammer face with three short claw-like prongs on one side, and a long curved beak-like spike on the other side. Just one weapon, nothing else.',
    'Mighty Hammer': 'A single mighty war hammer lying flat, seen from directly above, diagonally across the picture with its handle at the lower left and its head at the upper right: a long, ornate steel-bound haft, and across its top end a massive, ornate iron hammer head with two flat striking faces, set at a right angle to the haft like a letter T, covered in softly glowing runes. Just one weapon, nothing else.',
}
SPECIAL.update(WEAPONS)
# Armour: each piece gets its own shape, and each material a look of its
# own (iron dark and rough, steel bright, mithril silvery-white with a blue
# sheen, adamantite dark green-black, gold yellow).
ARMOUR = {
    'Pair of Leather Sandals':
        'A pair of simple leather sandals with thin straps, side by side.',
    'Pair of Leather Boots':
        'A pair of tall brown leather boots with laces, standing side by side.',
    'Pair of Iron Shod Boots':
        'A pair of heavy leather boots with toes, heels and shin plates of dark, rough, dull grey iron with spots of rust, standing side by side.',
    'Pair of Steel Shod Boots':
        'A pair of heavy leather boots with toes, heels and shin plates of bright, polished silver-grey steel, standing side by side.',
    'Pair of Mithril Shod Boots':
        'A pair of fine boots armoured with plates of gleaming silvery-white mithril with a soft blue sheen, light and flawless, standing side by side.',
    'Pair of Ethereal Slippers':
        'A pair of soft, pale, translucent slippers that shimmer like mist, side by side.',
    'Hard Leather Cap':
        'A single round, close-fitting cap of hardened brown leather, resting on its own.',
    'Metal Cap':
        'A single simple round metal skullcap of plain grey metal, resting on its own.',
    'Iron Helm':
        'A single closed helmet of dark, rough, dull grey iron with spots of rust with a nose guard and riveted bands, resting on its own.',
    'Steel Helm':
        "A single knight's great helm of bright, polished silver-grey steel with a narrow eye slit and breathing holes, resting on its own.",
    'Iron Crown':
        'A single crown of dark, rough, dull grey iron with spots of rust, a plain band with simple points, resting on its own.',
    'Golden Crown':
        'A single crown of shining yellow gold with tall points, resting on its own.',
    'Jewel Encrusted Crown':
        'A single crown of shining yellow gold encrusted with rubies, emeralds and sapphires, resting on its own.',
    'Massive Iron Crown':
        'A single huge, massive crown of black iron set with three brilliant white jewels, resting on its own.',
    'Robe':
        'A single plain cloth robe with wide sleeves and a hood, standing upright on its own, hollow and empty, seen from the front.',
    'Soft Leather Armour':
        'A single soft, supple brown leather jerkin with laces down the front, standing upright on its own, hollow and empty, seen from the front.',
    'Studded Leather Armour':
        'A single brown leather jerkin covered in rows of small round metal studs, standing upright on its own, hollow and empty, seen from the front.',
    'Hard Leather Armour':
        'A single cuirass of thick, stiff, moulded dark brown leather shaped to the chest, standing upright on its own, hollow and empty, seen from the front.',
    'Leather Scale Mail':
        'A single coat of small overlapping brown leather scales, standing upright on its own, hollow and empty, seen from the front.',
    'Metal Scale Mail':
        "A single coat of overlapping dark, rough, dull grey iron with spots of rust scales like a fish's, standing upright on its own, hollow and empty, seen from the front.",
    'Chain Mail':
        'A single long-sleeved shirt of fine interlocking bright, polished silver-grey steel rings, standing upright on its own, hollow and empty, seen from the front.',
    'Augmented Chain Mail':
        'A single bright, polished silver-grey steel chain mail shirt reinforced with metal plates on the chest and shoulders, standing upright on its own, hollow and empty, seen from the front.',
    'Bar Chain Mail':
        'A single bright, polished silver-grey steel chain mail shirt woven with horizontal metal bars across it, standing upright on its own, hollow and empty, seen from the front.',
    'Metal Brigandine Armour':
        'A single brigandine coat of armour, standing upright on its own, hollow and empty, seen from the front: a sleeveless coat whose whole outside is covered in rows of small, overlapping rectangular steel plates, like roof tiles, each plate held by a brass rivet, over a dark red cloth backing that shows only at the edges. The steel plates are clearly visible.',
    'Partial Plate Armour':
        'A single bright, polished silver-grey steel breastplate and shoulder plates over a chain mail shirt, standing upright on its own, hollow and empty, seen from the front.',
    'Metal Lamellar Armour':
        'A single coat of many small rectangular dark, rough, dull grey iron with spots of rust plates laced together in rows, standing upright on its own, hollow and empty, seen from the front.',
    'Full Plate Armour':
        "A single complete knight's suit of bright, polished silver-grey steel plate armour, standing upright on its own, hollow and empty, seen from the front.",
    'Ribbed Plate Armour':
        'A single suit of bright, polished silver-grey steel plate armour with raised ridges and fluting running down every plate, standing upright on its own, hollow and empty, seen from the front.',
    'Mithril Chain Mail':
        'A single shirt of fine interlocking rings of gleaming silvery-white mithril with a soft blue sheen, light and flawless, standing upright on its own, hollow and empty, seen from the front.',
    'Mithril Plate Mail':
        'A single elegant suit of plate armour of gleaming silvery-white mithril with a soft blue sheen, light and flawless, standing upright on its own, hollow and empty, seen from the front.',
    'Adamantite Plate Mail':
        'A single massive suit of plate armour of heavy, dark green-black adamantite with a hard glinting lustre, standing upright on its own, hollow and empty, seen from the front.',
    'Cloak':
        'A single plain brown woollen hooded cloak, neatly folded.',
    'Fur Cloak':
        'A single thick cloak of shaggy brown and grey fur, neatly folded.',
    'Elven Cloak':
        'A single elven cloak of soft grey-green cloth that shimmers like leaves, with a leaf-shaped silver clasp, neatly folded.',
    'Ethereal Cloak':
        'A single pale, translucent, misty cloak that shimmers faintly, neatly folded.',
    'Set of Leather Gloves':
        'A pair of brown leather gloves, lying side by side.',
    'Set of Gauntlets':
        "A pair of full plate-armour gauntlets, a knight's metal gloves, lying flat side by side, palms down, empty: each one a complete glove with five separate, fully covered fingers and a thumb made of small overlapping bright, polished silver-grey steel plates, a plated back of the hand and a flared cuff over the wrist.",
    'Set of Mithril Gauntlets':
        "A pair of full plate-armour gauntlets, a knight's metal gloves, lying flat side by side, palms down, empty: each one a complete glove with five separate, fully covered fingers and a thumb made of small overlapping gleaming silvery-white mithril plates, a plated back of the hand and a flared cuff over the wrist, shining with a soft blue sheen.",
    'Set of Caestus':
        "A pair of empty caestus, ancient boxers' fighting wraps, lying flat side by side with no hands inside them: each one a flat, fingerless strap of brown leather wound into a loose ring, with a hard leather band across the knuckles studded with iron spikes. Empty, flat, no hands, no fingers.",
    "Set of Alchemist's Gloves":
        "A pair of long, stained, reddish leather alchemist's gloves with small glass vials tucked into the cuffs, lying side by side.",
    'Wicker Shield':
        'A single round shield of woven wicker, seen from the front.',
    'Small Metal Shield':
        'A single small round buckler of bright, polished silver-grey steel with a central boss, seen from the front.',
    'Leather Shield':
        'A single round wooden shield covered in brown leather with a metal rim, seen from the front.',
    'Large Metal Shield':
        'A single large kite-shaped shield of bright, polished silver-grey steel, seen from the front.',
    'Mithril Shield':
        'A single large shield of gleaming silvery-white mithril with a soft blue sheen, light and flawless, engraved with elven patterns, seen from the front.',
    'Black Dragon Scale Mail':
        'A single suit of dragon scale armour made of overlapping glossy black dragon scales, with a high collar and long sleeves, standing upright on its own, hollow and empty, seen from the front.',
    'Blue Dragon Scale Mail':
        'A single suit of dragon scale armour made of overlapping deep blue, crackling with small sparks dragon scales, with a high collar and long sleeves, standing upright on its own, hollow and empty, seen from the front.',
    'White Dragon Scale Mail':
        'A single suit of dragon scale armour made of overlapping frosty white, rimed with ice dragon scales, with a high collar and long sleeves, standing upright on its own, hollow and empty, seen from the front.',
    'Red Dragon Scale Mail':
        'A single suit of dragon scale armour made of overlapping fiery red, glowing at the edges dragon scales, with a high collar and long sleeves, standing upright on its own, hollow and empty, seen from the front.',
    'Green Dragon Scale Mail':
        'A single suit of dragon scale armour made of overlapping poisonous green dragon scales, with a high collar and long sleeves, standing upright on its own, hollow and empty, seen from the front.',
    'Multi-Hued Dragon Scale Mail':
        'A single suit of dragon scale armour made of overlapping rainbow-coloured, each scale a different colour dragon scales, with a high collar and long sleeves, standing upright on its own, hollow and empty, seen from the front.',
    'Shining Dragon Scale Mail':
        'A single suit of dragon scale armour made of overlapping brilliant, glowing pearly white dragon scales, with a high collar and long sleeves, standing upright on its own, hollow and empty, seen from the front.',
    'Law Dragon Scale Mail':
        'A single suit of dragon scale armour made of overlapping silver, perfectly regular, geometric dragon scales, with a high collar and long sleeves, standing upright on its own, hollow and empty, seen from the front.',
    'Gold Dragon Scale Mail':
        'A single suit of dragon scale armour made of overlapping shining gold dragon scales, with a high collar and long sleeves, standing upright on its own, hollow and empty, seen from the front.',
    'Chaos Dragon Scale Mail':
        'A single suit of dragon scale armour made of overlapping swirling, ever-shifting purple and black dragon scales, with a high collar and long sleeves, standing upright on its own, hollow and empty, seen from the front.',
    'Balance Dragon Scale Mail':
        'A single suit of dragon scale armour made of overlapping half silver and half purple dragon scales, with a high collar and long sleeves, standing upright on its own, hollow and empty, seen from the front.',
    'Power Dragon Scale Mail':
        'A single suit of dragon scale armour made of overlapping iridescent, shimmering with radiant power dragon scales, with a high collar and long sleeves, standing upright on its own, hollow and empty, seen from the front.',
}
SPECIAL.update(ARMOUR)
# Missile weapons and ammunition: bows drew wrong and arrows came out in
# odd bundles, so each gets its own shape (bows upright, strung like a D).
MISSILES = {
    'Sling':
        "A shepherd's sling laid out flat, seen from directly above, running diagonally across the whole picture from the lower left corner to the upper right corner: in the middle a small oval leather pouch holding one round grey stone, and from each end of the pouch one very long, thin braided leather cord, each cord as long as an arm and many times longer than the pouch, running out in opposite directions so the whole sling makes one long, straight line with the small pouch at its centre. One cord ends in a small loop, the other in a knot. Just one sling, nothing else.",
    'Short Bow':
        "A single strung short hunting bow lying flat, seen from directly above, standing upright in the picture: a smooth brown wooden bow bent in a shallow, gentle curve, like a thin crescent moon, with a leather-wrapped grip in its middle and its two tips curving very slightly back outward, and one thin, taut, straight bowstring running from tip to tip. The bow is only gently bent, much taller than it is wide, the way a real strung bow looks at rest. Just one bow, nothing else.",
    'Long Bow':
        'A single strung longbow, tall and slender, lying flat, seen from directly above, shaped exactly like a capital letter D: the pale yew bow is the curved side of the D and one thin, taut, straight bowstring is the straight side, the string tied tightly to both tips of the bow, top and bottom the same, with a leather-wrapped grip in the middle of the curve.',
    'Light Crossbow':
        "A single medieval light crossbow lying flat, seen from directly above, pointing straight up the picture: a straight, plain wooden tiller, a simple squared beam of dark wood, with a small iron trigger lever underneath near its lower end, and at its top, front end one short curved steel bow fixed crosswise like the top bar of a letter T, its string pulled straight back from both bow tips to a catch on the middle of the tiller, making a triangle. An old hand-made medieval weapon of wood, iron and cord, like those of the Hundred Years' War.",
    'Heavy Crossbow':
        "A single medieval heavy siege crossbow lying flat, seen from directly above, pointing straight up the picture: a long, thick, straight wooden tiller, a plain squared beam of dark wood bound with iron bands, with a simple iron winding crank at its lower end, and at its top, front end one big, thick curved steel bow fixed crosswise like the top bar of a letter T, wider than the tiller is long, its thick cord pulled straight back from both bow tips to a catch on the middle of the tiller, making a triangle. An old hand-made medieval weapon of wood, iron and cord, like those of the Hundred Years' War.",
    'Arrow':
        'A single plain wooden arrow lying diagonally across the picture from the lower left to the upper right: one long thin straight shaft, with one pointed iron arrowhead only at the upper right end, and three grey goose feathers only at the lower left end. One head, one set of feathers, nothing else.',
    'Seeker Arrow':
        'A single long, straight black arrow lying diagonally across the picture from the lower left to the upper right, with a sleek barbed steel arrowhead at the upper right end and bright red feathers at the lower left end, glowing faintly along the shaft. Just one arrow, nothing else.',
    'Mithril Arrow':
        'A single long, straight arrow lying diagonally across the picture from the lower left to the upper right, its shaft and arrowhead of gleaming silvery-white mithril with a soft blue sheen, the arrowhead at the upper right end and white feathers at the lower left end. Just one arrow, nothing else.',
    'Bolt':
        'A single crossbow bolt, a short, thick arrow, lying diagonally across the picture from the lower left to the upper right: a stout wooden shaft as long as a hand and a half, with one sharp, pointed iron head only at the upper right end, and two short, stiff leather fins only at the lower left end. One point, one set of fins, nothing else.',
    'Seeker Bolt':
        'A single crossbow bolt, a short, thick arrow, lying diagonally across the picture from the lower left to the upper right: a stout black shaft as long as a hand and a half, with one sleek, sharp, pointed steel head only at the upper right end, and two short red fins only at the lower left end, glowing faintly. One point, one set of fins, nothing else.',
    'Mithril Bolt':
        'A single crossbow bolt, a short, thick arrow, lying diagonally across the picture from the lower left to the upper right, made of gleaming silvery-white mithril with a soft blue sheen: a stout shaft as long as a hand and a half, with one sharp, pointed head only at the upper right end, and two short white fins only at the lower left end. One point, one set of fins, nothing else.',
    'Iron Shot':
        'A small heap of round, dull, dark grey iron balls the size of marbles.',
    'Mithril Shot':
        'A small heap of round balls of gleaming silvery-white mithril with a soft blue sheen, the size of marbles.',
}
SPECIAL.update(MISSILES)
SCROLL = 'A single neatly rolled parchment scroll lying on its side, one smooth, even cylinder of cream-coloured parchment with crisp, straight ends, tied with one thin brown cord in the exact middle, halfway between its two ends. On the knot in the middle sits a small {seal} wax seal, a little round dot of {seal} wax much smaller than the width of the scroll, facing the viewer and clearly visible.'
# What each wood and metal looks like: "made of copper" alone drew the same brown stick.
MATERIALS = {
    'aspen': 'pale, creamy-white aspen wood',
    'balsa': 'very pale, almost white, soft balsa wood',
    'banyan': 'grey-brown banyan wood with a twisting, ropy grain',
    'birch': 'birch wood still in its white bark with black streaks',
    'cedar': 'reddish-pink cedar wood',
    'cottonwood': 'pale greyish-tan cottonwood',
    'cypress': 'honey-yellow cypress wood',
    'dogwood': 'pale tan, fine-grained dogwood',
    'elm': 'medium brown elm wood with a wavy grain',
    'eucalyptus': 'smooth eucalyptus wood with patchy grey, cream and pale green bark',
    'hemlock': 'light reddish-brown hemlock wood',
    'hickory': 'two-toned hickory wood, cream streaked with brown',
    'ironwood': 'very dark, almost black ironwood',
    'locust': 'golden yellow-green locust wood',
    'mahogany': 'deep reddish-brown polished mahogany',
    'maple': 'pale cream maple wood with a faint grain',
    'mulberry': 'golden orange-brown mulberry wood',
    'oak': 'medium brown oak with a strong, open grain',
    'pine': 'pale yellow pine wood with dark knots',
    'redwood': 'deep red redwood',
    'rosewood': 'dark purple-brown rosewood with black streaks',
    'spruce': 'very pale, creamy-white spruce wood',
    'sycamore': 'sycamore wood in pale, mottled grey and cream bark',
    'teak': 'warm golden-brown oiled teak',
    'walnut': 'dark chocolate-brown walnut wood',
    'mistletoe': 'smooth, pale greenish-gold mistletoe wood with a faintly twisting grain',
    'hawthorn': 'grey-brown hawthorn wood with a few short thorns',
    'bamboo': 'a segmented stalk of yellow-green bamboo',
    'silver birch': 'silver birch in shining silvery-white bark',
    'hazel': 'hazel wood in smooth, glossy coppery-brown bark',
    'golden': 'wood covered in bright gold leaf',
    'blackthorn': 'black, knobbly blackthorn wood with small thorns',
    'gnarled': 'twisted, knotted, gnarled dark brown wood',
    'ivory': 'smooth, creamy-white ivory',
    'willow': 'pale, slender greenish-tan willow wood',
    'aluminium': 'dull, matte light silver-grey aluminium',
    'cast iron': 'rough, pitted, dark grey cast iron',
    'chromium': 'mirror-bright, bluish chrome',
    'copper': 'shiny reddish-orange copper',
    'gold': 'bright, rich yellow gold',
    'engraved gold': 'rich yellow gold covered all over in fine engraved scrollwork',
    'silver-gilt': 'silver thinly gilded with gold, warm gold with pale silver showing at the edges',
    'polished steel': 'mirror-bright polished steel',
    'white gold': 'pale, creamy white gold with a faint warm tint',
    'rusted steel': 'dull grey steel blotched with orange-brown rust',
    'adamantite': 'dark, gleaming green-black adamantite metal, hard and polished',
    'iron': 'plain dark grey iron',
    'magnesium': 'bright silvery-white magnesium with a powdery sheen',
    'molybdenum': 'dull silver-grey molybdenum with a faint blue tint',
    'nickel': 'warm silver nickel with a faint yellow tint',
    'rusty': 'iron covered in flaking orange-brown rust',
    'rusty iron': 'iron covered in flaking orange-brown rust',
    'silver': 'bright, shining white silver',
    'steel': 'polished blue-grey steel',
    'tin': 'soft, dull pale grey tin',
    'titanium': 'dark grey titanium with a rainbow blue-purple sheen',
    'tungsten': 'heavy, dark gunmetal-grey tungsten',
    'zirconium': 'pale grey-white zirconium with a faint golden sheen',
    'zinc': 'dull bluish-grey zinc with a crystalline pattern',
    'mithril': 'gleaming silvery-white mithril with a soft blue sheen',
    'runed': 'dark metal engraved all over with softly glowing blue runes',
    'bronze': 'warm brownish-gold bronze',
    'brass': 'bright, brassy yellow brass',
    'platinum': 'heavy, bright white-grey platinum',
    'lead': 'dull, soft, dark blue-grey lead',
    'pewter': 'dull, soft grey pewter with a dark patina',
    'aluminium-plated': 'dark iron thinly plated with dull, matte light silver-grey aluminium, the plating worn through to the dark iron in places',
    'copper-plated': 'dark iron thinly plated with shiny reddish-orange copper, the plating worn through to the dark iron in places',
    'gold-plated': 'dark iron thinly plated with bright, rich yellow gold, the plating worn through to the dark iron in places',
    'nickel-plated': 'dark iron thinly plated with warm silver nickel with a faint yellow tint, the plating worn through to the dark iron in places',
    'silver-plated': 'dark iron thinly plated with bright, shining white silver, the plating worn through to the dark iron in places',
    'tin-plated': 'dark iron thinly plated with soft, dull pale grey tin, the plating worn through to the dark iron in places',
    'zinc-plated': 'dark iron thinly plated with dull bluish-grey zinc with a crystalline pattern, the plating worn through to the dark iron in places',
    'mithril-plated': 'dark iron thinly plated with gleaming silvery-white mithril with a soft blue sheen, the plating worn through to the dark iron in places',
    'lead-plated': 'dark iron thinly plated with dull, soft, dark blue-grey lead, the plating worn through to the dark iron in places',
}
STAFF = 'A single simple magic staff lying diagonally across the picture, its base at the lower left and its top at the upper right: one long, straight pole of {m}, decorated only with a few simple carved grooves and a leather wrapping around the grip, both ends plain and rounded. No knob, no crystal, no head and nothing on top: it is just a plain pole.'
ROD = 'A single magic rod lying diagonally across the picture, its base at the lower left and its head at the upper right: like a metal staff but shorter, about as long as an arm, a straight round shaft of {m}. It has a grip wrapped in dark leather near the base, a few raised metal rings along the shaft, and a small, rounded, flanged metal head at the upper right end. The whole rod is inside the picture with empty space beyond both ends. Not a bar, not an ingot, not a cylinder, not a core.'
WAND = 'A single magic wand lying diagonally across the picture, its handle at the lower left and its tip at the upper right: a decorative handle of {m} with carved bands and a small round pommel, and then a slim, straight, smooth shaft of {m} tapering to a plain, blunt tip at the upper right. Nothing on the tip.'
RING = 'A single finger ring of {n}, standing upright on its band, seen from the front and slightly above at a three-quarter angle, the stone or top of the ring facing the viewer and the round band clearly visible below it as an open loop. No hand, no finger, no shadow and no reflection: it floats in empty space.'
AMULET = 'A necklace laid out flat in a small round circle, seen from directly above: its fine but clearly visible chain lies in one complete, closed loop in the middle of the picture, a relaxed, slightly uneven, roughly round loop as if casually set down, not a perfect circle, and a large amulet pendant of {n}, about a third as wide as the circle, lies at the bottom of the circle. The whole circle of chain is inside the picture; nothing hanging, nothing running out of the picture.'
# Rings named after a metal are plain bands of it, with no stone.
PLAIN_RING = 'A single plain finger ring: a simple, smooth band made entirely of {m}, with no stone, no gem, no setting and no engraving. It stands upright on its edge, seen from the front and slightly above at a three-quarter angle, so the round band shows clearly as an open loop. No hand, no finger, no shadow and no reflection: it floats in empty space.'
METAL_RINGS = {"gold", "silver", "platinum", "bronze", "adamantite", "copper", "iron", "steel", "mithril"}
GEMS = {"garnets", "opals", "sapphires", "rubies", "diamonds", "emeralds", "amethysts"}


def _pos(m):
    return int(m.group(4 if m.re is OBJ else 3), 16) - 0x80, \
        int(m.group(3 if m.re is OBJ else 2), 16) - 0x80


def flavours():
    """flavour index -> (tval, text) from lib/gamedata/flavor.txt."""
    out, tval = {}, None
    for line in (ROOT / "lib" / "gamedata" / "flavor.txt").read_text().splitlines():
        parts = line.split(":")
        if parts[0] == "kind":
            tval = parts[1]
        elif parts[0] == "flavor":
            out[int(parts[1])] = (tval, parts[3] if len(parts) > 3 else "")
        elif parts[0] == "fixed":
            out[int(parts[1])] = (tval, parts[4] if len(parts) > 4 else "")
    return out


def subject(tval, name, key=""):
    """What FLUX should draw for an item."""
    if name in SPECIAL:
        return SPECIAL[name]
    n = re.sub(r"^(Pair|Set) of ", "", name)
    pick = lambda opts: opts[zlib.crc32((key or name).encode()) % len(opts)]
    if tval == "sword":
        return f"A single {n}: a medieval sword with its blade, crossguard and hilt, lying diagonally."
    if tval == "hafted":
        return f"A single {n}: a medieval blunt weapon with a handle and a heavy head, lying diagonally."
    if tval == "polearm":
        return f"A single {n}: a medieval polearm, a long wooden shaft with a metal head, lying diagonally."
    if tval == "digger":
        return f"A single {n}: a digging tool with a wooden handle, lying diagonally."
    if tval == "bow":
        return f"A single {n}, with its string, lying diagonally."
    if tval == "arrow":
        return f"Three {n}s with feathered fletching, lying side by side diagonally."
    if tval == "bolt":
        return f"Three short crossbow {n}s, lying side by side diagonally."
    if tval == "shot":
        return f"A small heap of round {n} sling bullets."
    if tval in ("soft armour", "hard armour", "dragon armour"):
        return (f"A single suit of {n} body armour laid out flat on its own, as if on a "
                "shop table, seen from the front.")
    if tval == "boots":
        return f"A pair of {n} standing side by side."
    if tval == "gloves":
        return f"A pair of {n} lying side by side."
    if tval == "helm":
        return f"A single {n}, a helmet, resting on its own."
    if tval == "crown":
        return f"A single {n}, resting on its own."
    if tval == "shield":
        return f"A single {n}, a shield, seen from the front."
    if tval == "cloak":
        return f"A single {n}, a cloak, neatly folded."
    if tval == "light":
        return f"A single {n}, a light source, standing on its own."
    if tval == "flask":
        return "A small glass flask of golden lamp oil with a cork stopper."
    if tval == "food":
        return f"{n}: food for a traveller, shown on its own."
    if tval == "chest":
        return f"A closed {n}, a treasure chest with a lock."
    if tval == "gold":
        what = f"cut, sparkling {n}" if n.lower() in GEMS else f"{n} coins"
        return f"A small heap of {what}."
    if tval in BOOKS:
        return BOOK.format(colour=BOOK_COLOURS.get(name.strip("[]"), "brown"), style=BOOKS[tval])
    if tval == "scroll":
        seal = "shining gold" if name.startswith("*") else pick(SEALS)
        # The seal goes first: further back, FLUX often left it out.
        return SCROLL.format(seal=seal)
    if tval == "potion":
        return f"A small round glass potion bottle with a cork stopper, filled with {n} liquid."
    if tval == "ring":
        if n.lower() in METAL_RINGS:
            return PLAIN_RING.format(m=MATERIALS.get(n.lower(), n.lower()))
        return RING.format(n=n)
    if tval == "amulet":
        return AMULET.format(n=n)
    if tval == "staff":
        return STAFF.format(m=MATERIALS.get(n.lower(), n))
    if tval == "wand":
        return WAND.format(m=MATERIALS.get(n.lower(), n))
    if tval == "rod":
        return ROD.format(m=MATERIALS.get(n.lower(), n))
    if tval == "mushroom":
        return f"A single {n} mushroom."
    if tval == "bag":
        return BAGS[name]
    if name == "<pile>":
        return "A small jumbled pile of adventurer's gear: a bundle, a bottle and a rolled scroll."
    if name == "<unknown treasure>":
        return "A small heap of glittering coins and gems."
    if name == "<unknown item>":
        return "A small plain cloth bundle tied with string."
    return f"A single {n}."


def bag_positions():
    """Bag name -> (column, row): EXTRA_ROW, after the non-binary players."""
    first = sum(1 for t in player_tiles() if t["look"] == "androgynous")
    return {name: (first + i, EXTRA_ROW) for i, name in enumerate(BAGS)}


def new_item_positions():
    """New item name -> (column, row): EXTRA_ROW, after the bags."""
    first = sum(1 for t in player_tiles() if t["look"] == "androgynous") + len(BAGS)
    return {name: (first + i, EXTRA_ROW) for i, name in enumerate(NEW_ITEMS)}


def item_tiles():
    tiles, seen = [], set()
    for line in (SHOCKBOLT / "graf-shb-dark.prf").read_text(encoding="utf-8").splitlines():
        m = OBJ.match(line)
        if not m:
            continue
        tval, name = m.group(1), m.group(2)
        pos = _pos(m)
        if pos in seen:
            continue
        seen.add(pos)
        sl = slug(f"item {tval} {name}")
        if name.startswith("*"):
            sl += "-star"
        tiles.append({"slug": sl, "name": name.strip("<>").capitalize()
                      if name.startswith("<") else name, "tval": tval, "pos": pos,
                      "subject": subject(tval, name)})

    names = flavours()
    for line in (SHOCKBOLT / "flvr-shb.prf").read_text(encoding="utf-8").splitlines():
        m = FLV.match(line)
        if not m or int(m.group(1)) not in names:
            continue
        pos = _pos(m)
        if pos in seen:
            continue
        seen.add(pos)
        tval, text = names[int(m.group(1))]
        label = f"{text} {tval}" if text else f"Unread {tval} {m.group(1)}"
        tiles.append({"slug": slug(f"flavour {tval} {text or m.group(1)}"),
                      "name": label[0].upper() + label[1:], "tval": tval, "pos": pos,
                      "subject": subject(tval, text.lower(), key=m.group(1))})

    for name, pos in bag_positions().items():
        tiles.append({"slug": slug(f"item bag {name}"), "name": name, "tval": "bag",
                      "pos": pos, "subject": subject("bag", name), "new": True})
    for name, pos in new_item_positions().items():
        tval, text = NEW_ITEMS[name]
        tiles.append({"slug": slug(f"item {tval} {name}"), "name": name, "tval": tval,
                      "pos": pos, "subject": text, "new": True})
    return tiles


def item_positions():
    return {t["slug"]: t["pos"] for t in item_tiles()}


if __name__ == "__main__":
    ts = item_tiles()
    print(len(ts), "item tiles")
    for t in ts[::40]:
        print(t["pos"], t["slug"], "|", t["subject"])

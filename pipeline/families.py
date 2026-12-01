"""Anatomy templates for monster families FLUX gets wrong.

Each template describes the body plan in plain shapes, with analogies FLUX
knows well (a mermaid, a greyhound, a tornado), and goes at the very start
of the prompt, before the game's flavour text. Everything is phrased as what
should be there: naming a thing, even with "no", makes FLUX draw it.

Templates may use:
  {x}      the monster's name without its family word, e.g. "fire" for
           "fire vortex", "metallic green" for "metallic green centipede"
  {heads}  the number of heads, for hydras ("2-headed hydra" -> two)

FAMILIES maps a monster base to a list of (words in the lower-cased name,
template); the first match wins, and None matches anything left.
"""

FAMILIES = {
    "naga": [
        (("gorgon",),
         "Like a mermaid, but with a long coiled snake's tail instead of a fish tail: "
         "a woman's head, arms and torso down to the waist, [naga_top], living snakes writhing in "
         "place of her hair, and from the waist down one thick scaled serpent body "
         "coiled beneath her."),
        (("spirit",),
         "Like a mermaid, but with a long coiled snake's tail instead of a fish tail: "
         "a pale, ghostly, translucent woman's head, arms and torso down to the waist, [naga_top], "
         "and from the waist down one thick translucent serpent body coiled beneath her."),
        (("guardian",),
         "Like a mermaid, but with a long coiled snake's tail instead of a fish tail: "
         "a stern woman's head, arms and torso down to the waist, [naga_top], and from the waist "
         "down one huge, thick, bronze-scaled serpent body coiled beneath her."),
        (None,
         "Like a mermaid, but with a long coiled snake's tail instead of a fish tail: "
         "a woman's head, arms and torso down to the waist, [naga_top], and from the waist down "
         "one thick {x} scaled serpent body coiled beneath her."),
    ],
    "hybrid": [
        (("harpy",),
         "A wild-haired woman's face, head and bare shoulders rising from the "
         "feathered body of a huge {x} eagle: the woman's head where the bird's head "
         "would be, broad {x} wings, a feathered chest and an eagle's talons for feet."),
        (("hippogriff",),
         "Front half an eagle, back half a horse: an eagle's head, feathered wings "
         "and front talons joined to a horse's body, hind legs and tail."),
        (("griffon",),
         "An eagle's head, feathered wings and front talons joined to a lion's "
         "body, hind legs and tufted tail."),
        (("gorgimaera",),
         "A lion's body with three heads side by side on its shoulders: a lion's "
         "head, a goat's head, and a woman's head with snakes for hair."),
        (("chimaera",),
         "A lion's body with three heads side by side on its shoulders: a lion's "
         "head, a goat's head and a dragon's head, with leathery bat-like wings."),
        (("manticore",),
         "A lion's body with a bearded man's face, leathery bat-like wings, and a "
         "long tail ending in a cluster of iron spikes."),
        (("minotaur",),
         "A huge muscular man standing upright on two legs, with a bull's head and "
         "horns, a bull's hoofed feet and a tufted tail."),
        (("jabberwock",),
         "A tall, thin dragon-like creature standing upright on two clawed legs: a "
         "long neck, a fish-like head with buck teeth and long whiskers, leathery "
         "bat wings and long talons."),
    ],
    "centipede": [
        (("stegocentipede",),
         "Seen from above: a huge, long, flat centipede body of many identical "
         "segments, one pair of thin jointed legs on every segment, heavy armour "
         "plates along its back, massive mandibles and a spiked tail."),
        (("carrion crawler",),
         "Seen from above: a long, flat, slimy centipede body of many identical "
         "segments, one pair of thin jointed legs on every segment, and a ring of "
         "long glowing tentacles around its head."),
        (None,
         "Seen from above: a long, flat {x} centipede body of many identical "
         "segments, one pair of thin jointed legs on every segment, two long "
         "antennae at the head and curved fangs."),
    ],
    "worm": [
        (("purple worm",),
         "One single enormous purple worm: a thick, segmented, tube-shaped body "
         "rearing up, its huge round mouth ringed with teeth."),
        (("wereworm",),
         "One single huge grey worm rearing up: a thick, segmented, tube-shaped "
         "body dripping acid, with a round mouth full of fangs."),
        (None,
         "A low, tangled heap of dozens of small, smooth {x} worms, each the size of "
         "a finger, piled together in a mound."),
    ],
    "icky thing": [
        (("bloodshot",),
         "A small, round, smooth blob of soft flesh like a big slug curled into a "
         "ball, with one large bloodshot eye."),
        (None,
         "A small, round, smooth {x} blob of soft flesh, like a big slug curled into "
         "a ball, with two tiny dull eyes."),
    ],
    "jelly": [
        (("gelatinous cube",),
         "A large, perfectly cube-shaped block of clear jelly, with bones and "
         "rusty objects suspended inside it."),
        (("ooze",),
         "A low, spreading {x} puddle of thick slime, bubbling, with a few "
         "drips rising from it."),
        (None,
         "A large, round, wobbling mound of {x} jelly, like a huge pudding."),
    ],
    "mold": [
        (None,
         "A low, rounded, furry cushion of {x} mould spreading flat over a stone, "
         "like the fuzz of mould on old bread magnified: soft fine filaments and a "
         "velvety surface."),
    ],
    "mushroom": [
        (("shambling mound",),
         "A shambling heap of rotting vegetation: tangled vines, wet leaves and roots "
         "piled into a rough, lumpy mound that drags itself along."),
        (("memory moss",),
         "A low, soft mat of thick green moss, like a cushion of forest moss."),
        (None,
         "A cluster of {x} giant toadstools growing together from one spot, with "
         "thick stalks and broad caps."),
    ],
    "vortex": [
        # "Standing on its tip" drew funnels planted in the ground; they float.
        (("wiruin",),
         "A huge, roaring tornado of icy water and frost floating in mid-air, high "
         "above the ground: a spinning funnel, wide and churning at the top, twisting "
         "down to a thin point at the bottom with empty air beneath it, small "
         "whirlpools spinning off its edges."),
        (("storm of unmagic",),
         "A huge, howling tornado of grey-black emptiness floating in mid-air, high "
         "above the ground: a spinning funnel, wide at the top, twisting down to a thin "
         "point at the bottom with empty air beneath it, scraps of broken glowing "
         "runes being torn apart inside it."),
        (None,
         "A small, spinning tornado of {x} floating in mid-air, high above the ground: "
         "a funnel, wide and swirling at the top, twisting down to a thin point at "
         "the bottom with empty air beneath it, nothing touching the ground."),
    ],
    "zephyr hound": [
        (("tindalos",),
         "A lean, gaunt hound like a greyhound, standing on four legs, its body "
         "twisted and angular as if made of sharp corners."),
        (None,
         "A lean, sleek hound like a greyhound, standing on four legs, its coat "
         "made of {x}."),
    ],
    # Quylthulgs: "like a giant brain" drew brains. They are heaps of veined
    # flesh, each a little different (game text); more specific names first.
    "quylthulg": [
        (("qlzqqlzuup",),
         'A shapeless, lumpy mound of raw, glistening flesh slumped in a heap, like a pile of raw meat and organs, its skin stretched thin and criss-crossed with thick, bulging, throbbing veins, '
         'gigantic and seething, its skin rippling through bands of violet, red, green and blue.'),
        (("master",),
         'A shapeless, lumpy mound of raw, glistening flesh slumped in a heap, like a pile of raw meat and organs, its skin stretched thin and criss-crossed with thick, bulging, throbbing veins, '
         'huge and seething, its flesh tinged blue, with small half-formed limbs, claws and mouths budding from its surface.'),
        (("greater demonic",),
         'A shapeless, lumpy mound of raw, glistening flesh slumped in a heap, like a pile of raw meat and organs, its skin stretched thin and criss-crossed with thick, bulging, throbbing veins, '
         'huge, of blistered light red flesh with small curling horns poking out, wreathed in thick yellow sulphur smoke.'),
        (("greater draconic",),
         'A shapeless, lumpy mound of raw, glistening flesh slumped in a heap, like a pile of raw meat and organs, its skin stretched thin and criss-crossed with thick, bulging, throbbing veins, '
         'huge, covered in patches of multi-coloured dragon scales.'),
        (("greater rotting",),
         'A shapeless, lumpy mound of raw, glistening flesh slumped in a heap, like a pile of raw meat and organs, its skin stretched thin and criss-crossed with thick, bulging, throbbing veins, '
         'huge, of sagging, light brown rotting flesh with greenish patches of decay and oozing sores.'),
        (("demonic",),
         'A shapeless, lumpy mound of raw, glistening flesh slumped in a heap, like a pile of raw meat and organs, its skin stretched thin and criss-crossed with thick, bulging, throbbing veins, '
         'of blistered dark red flesh with small curling horns poking out, with wisps of yellow sulphur smoke.'),
        (("draconic",),
         'A shapeless, lumpy mound of raw, glistening flesh slumped in a heap, like a pile of raw meat and organs, its skin stretched thin and criss-crossed with thick, bulging, throbbing veins, '
         'made from a bloated dragon carcass: patches of green scaly hide, a few bare ribs and a slumped dragon skull sunk into the swollen flesh.'),
        (("rotting",),
         'A shapeless, lumpy mound of raw, glistening flesh slumped in a heap, like a pile of raw meat and organs, its skin stretched thin and criss-crossed with thick, bulging, throbbing veins, '
         'of sagging brown rotting flesh with greenish patches of decay and oozing sores.'),
        (("nexus",),
         'A shapeless, lumpy mound of raw, glistening flesh slumped in a heap, like a pile of raw meat and organs, its skin stretched thin and criss-crossed with thick, bulging, throbbing veins, '
         'its flesh shot through with shifting purple and green light, its outline wavering and unstable.'),
        (None,
         'A shapeless, lumpy mound of raw, glistening flesh slumped in a heap, like a pile of raw meat and organs, its skin stretched thin and criss-crossed with thick, bulging, throbbing veins, '
         'of sickly yellow-pink flesh.'),
    ],
    "creeping coins": [
        (None,
         "A heap of hundreds of ordinary-looking {x} coins piled together like "
         "treasure. Looking closely, each single coin is its own tiny creature: a "
         "thin row of tiny sharp teeth along its rim and a few tiny spindly legs "
         "poking out from underneath the pile."),
    ],
    "zombie": [
        (("mummi",),
         "A walking dead {x} with a shrunken, dried face of tight brown leathery "
         "skin, a nose, lips and closed sunken eyes, its body wrapped from head to "
         "foot in old, dirty, loosely hanging linen bandages, with leathery skin "
         "showing through the gaps: a full, solid, fleshy figure."),
        (("ghoul", "ghast"),
         "A gaunt, hunched flesh-eater with a full body of tight, pallid grey skin "
         "over a thin frame, long clawed fingers and sharp teeth, a few small "
         "patches of bone showing through torn skin."),
        (None,
         "A walking dead {x} body: a full, solid body still covered in grey-green "
         "rotting skin and flesh and tattered clothes, with only small patches of "
         "bone showing through torn skin, sunken eyes, shambling."),
    ],
    "elemental": [
        (("wisp",), "A small floating ball of pale glowing light, like a lantern flame."),
        (("spirit",), "A small, swirling wisp of {x}, like a floating flame-shaped cloud."),
        (("invisible stalker",),
         "A faint, shimmering, barely-visible outline of a tall figure, like heat "
         "haze."),
        # "Huge ... heavy arms" drew muscular giants. Elementals are loose,
        # shifting masses of their element that only suggest a body.
        (("ariel",),
         "A tall, swirling column of wind and white cloud, only vaguely shaped like "
         "a graceful woman, with a hint of a face, long streaming hair of mist and "
         "arms of whirling air, no solid body, a faint crown of swirling cloud."),
        (("quaker",),
         "A tall, loose, crumbling heap of boulders, gravel and soil, only vaguely "
         "shaped like a person, with a rough head and two lumpy arms of stacked "
         "rock, stones falling away from it, a jagged crown of crystal on its head."),
        (("vargo",),
         "A tall, roaring column of fire, only vaguely shaped like a person, with "
         "two flickering arms of flame and a blazing head with a crown of white-hot "
         "fire, no solid body, sparks and smoke streaming off it."),
        (("waldern",),
         "A tall, rushing column of churning sea water and foam, only vaguely shaped "
         "like a person, with a hint of a bearded face, two arms of pouring water and "
         "a crown of foaming waves, no solid body."),
        (None,
         "A loose, shifting mass of {x}, only vaguely shaped like a person, with a "
         "rough hint of a head and two arms forming out of it, no muscles, no skin "
         "and no solid body, its edges constantly flowing and breaking apart."),
    ],
    # Demons: "a demon" drew the same winged, horned devil every time, but
    # Angband's demons take many shapes. Each gets its own body, from the
    # game text; only the ones the game calls winged or horned get wings or
    # horns. More specific names come first ("death quasit" before "quasit").
    "minor demon": [
        (("lemure",),
         "A shapeless, slumping mass of molten red flesh with a vaguely human head "
         "and shoulders, oozing and sagging like melting wax."),
        (("tengu",),
         "A wiry humanoid with a bright red face, a very long nose and wild white "
         "hair, in ragged robes, flickering in and out of sight in streaks of light."),
        (("homunculus",),
         "A tiny, wrinkled, grey-green manlike creature the size of a cat, with a "
         "pointed snout, small leathery bat wings and spiteful little eyes."),
        (("death quasit",),
         "A small, wiry black imp the size of a child, covered in spiked black "
         "armour plates, with long claws, moving in a blur like a whirlwind."),
        (("quasit",),
         "A tiny, wiry green-skinned imp the size of a cat, with long clawed "
         "fingers, pointed ears, small horns and a sharp-toothed grin, crouching."),
        (("draebor",),
         "A tiny red-skinned imp, a little larger than a cat, with small bat wings, "
         "little horns and a barbed tail, wearing a smug, sneering grin."),
        (("imp",),
         "A tiny red-skinned imp the size of a cat, with small bat wings, little "
         "horns and a barbed tail, grinning mischievously."),
        (("nruling",),
         "A human figure made entirely of living flame: a burning shape of orange "
         "fire with a head, arms and legs, little sparks dancing around it, lashing "
         "whips of fire from both hands."),
        (("bodak",),
         "A gaunt human figure made of dark red and black flames, with two burning "
         "white eyes in a hollow, hateful face."),
    ],
    "major demon": [
        (("vrock",),
         "A vulture-headed humanoid: a hulking man's body covered in grey feathers, "
         "a long bare neck, a vulture's hooked beak, huge feathered wings and long "
         "raking talons on its hands and feet."),
        (("glabrezu",),
         "A towering, muscular humanoid with a horned, dog-like head and four arms: "
         "two ordinary clawed hands and two huge crab-like pincers."),
        (("nalfeshnee",),
         "A huge, bloated, ape-like body with the head of a giant boar with tusks, "
         "tiny feathered wings, and flames running up and down its body."),
        (("marilith",),
         "Like a mermaid, but with a long coiled snake's tail instead of a fish tail: "
         "a woman's head and torso with six arms, each holding a curved sword, and "
         "from the waist down one thick green scaled serpent body coiled beneath her."),
        (("hezrou",),
         "A squat, toad-like reptile standing on two thick legs: warty grey-green "
         "skin, a hugely oversized jaw full of teeth, a stumpy lashing tail, and "
         "pools of frothing green acid around its feet."),
        (("barbazu",),
         "A lean, mottled red humanoid with pointed ears, a long tail, clawed hands "
         "and feet, and a long, wiry, snaky beard, holding a saw-toothed glaive."),
        (("bile demon",),
         "A huge, grotesquely fat red creature like a giant toad standing upright: a "
         "vast round belly, short thick legs, a wide drooling mouth and clouds of "
         "green fumes around it."),
        (("osyluth",),
         "A tall, gaunt humanoid made almost entirely of bones, with a skull-like "
         "head and a long, segmented scorpion's tail ending in a stinger."),
        (("gelugon",),
         "A towering, insect-like creature of pale blue ice standing upright, twelve "
         "feet tall, with great clawed hands, pincers around its mouth, a long "
         "spiked tail and frost swirling around it."),
        (("horned reaper",),
         "A giant humanoid in a tattered black hooded robe, a skull-like face with "
         "two great horns, wielding a massive, heavy scythe."),
        (("pit fiend",),
         "A giant humanoid with a scaly red body, great leathery bat wings, clawed "
         "hands and huge fangs dripping foul green liquid."),
        (("fury",),
         "A wild-haired woman with dark leathery wings, snakes twined through her "
         "hair, blood-red eyes and clawed hands, screaming with rage."),
        (("pazuzu",),
         "A winged humanoid with four great feathered wings, a snarling lion-like "
         "face, a scorpion's tail and an eagle's talons for feet."),
        (("lungorthin",),
         "A Balrog: a massive horned humanoid of black shadow, wreathed in blazing "
         "white fire and smoke, with great wings of shadow and smouldering red eyes, "
         "holding a whip of white flame."),
        (("balrog",),
         "A Balrog: a massive horned humanoid of black shadow, wreathed in roaring "
         "flames and smoke, with great wings of shadow, holding a whip of fire in "
         "one hand and a blazing sword in the other."),
    ],
    # Vampires: "undead" drew skeletons, but vampires have whole, living-
    # looking bodies, younger or older depending on how recently they fed.
    "vampire": [
        (("thuringwethil",),
         "A beautiful pale woman with whole, smooth, living-looking skin, long black "
         "hair, glowing red eyes and sharp fangs, in a flowing violet gown, with huge "
         "leathery bat wings spreading from her back."),
        (("sauron",),
         "A tall, terrible, lordly man with whole, smooth, ageless pale skin, black "
         "hair, burning eyes and sharp fangs, in black and purple armour with a vast "
         "dark cloak billowing around him like a storm cloud."),
        (("elder",),
         "A very old man with whole but thin, papery, deeply wrinkled pale skin, "
         "long white hair, sunken red eyes and long fangs, in rich dark red robes, "
         "hungry and gaunt but fully fleshed."),
        (("lord",),
         "An older aristocrat with whole, pale grey skin drawn tight over sharp "
         "cheekbones, swept-back silver hair, glowing red eyes and sharp fangs, in a "
         "dark blue high-collared cloak."),
        (("master",),
         "A tall, handsome man in the prime of life with whole, smooth, pale skin, "
         "dark slicked-back hair, red eyes and sharp fangs, in long dark green robes "
         "with a high collar."),
        (None,
         "A young, handsome man with whole, smooth, pale skin, flushed lips, dark "
         "slicked-back hair, red eyes and sharp fangs, in an elegant black "
         "high-collared coat and cloak, like a classic vampire count."),
    ],
    "killer beetle": [
        (None,
         "Seen from above: a giant {x} beetle with a hard, shiny, rounded shell, "
         "six jointed legs and large mandibles."),
    ],
    "dragon fly": [
        (None,
         "A giant {x} dragonfly: a long, thin, segmented body and four clear, "
         "veined wings spread flat."),
    ],
    "mimic": [
        (None,
         "An ordinary-looking {x} with a hidden mouth of sharp teeth and two "
         "small eyes."),
    ],
    "xorn": [
        (("umber hulk",),
         "A hulking, beetle-like creature standing on two legs, with a hard dark "
         "shell, huge clawed hands, large mandibles and four eyes."),
        (None,
         "A squat, barrel-shaped creature of rough stone with three arms and three "
         "legs spaced evenly around its body, and a wide toothed mouth on top."),
    ],
}

# Words removed from a name to get {x}: the family's own words, plus size
# and menace words that don't describe the look.
DROP = {"naga", "harpy", "centipede", "worm", "mass", "icky", "thing", "jelly",
        "ooze", "mold", "vortex", "hound", "coins", "creeping", "elemental",
        "spirit", "beetle", "dragon", "fly", "mimic", "giant", "killer", "great",
        "mushroom", "patch", "zombified", "mummified"}

# Hounds, vortices and elementals are named for an element; this says what
# that element looks like. Unique elementals are listed by name.
ELEMENTS = {
    "clear": "glassy, transparent air", "dark": "deep shadow", "light": "bright white light",
    "cold": "frost and ice crystals", "ice": "frost and ice crystals",
    "energy": "crackling blue lightning", "fire": "roaring flame",
    "air": "swirling wind and cloud", "earth": "rock and soil", "water": "churning water",
    "nexus": "shifting purple and green energy", "vibration": "rippling sound waves",
    "gravity": "warped, dark, bending space", "impact": "hard grey force",
    "inertia": "slow, heavy grey mist", "multi-hued": "rainbow-coloured energy",
    "nether": "black-green deathly mist", "plasma": "white-hot plasma",
    "time": "shimmering pale blue light", "chaos": "swirling multicoloured chaos",
    "aether": "glittering starry light", "shimmering": "shimmering light",
    "shardstorm": "whirling crystal shards", "magma": "glowing molten rock",
    "smoke": "billowing smoke", "ooze": "dripping slime",
    "ariel": "swirling wind and cloud", "quaker": "rock and soil",
    "vargo": "roaring flame", "waldern": "churning water",
}


# Were-beasts are named, not based: their bases are the animal's (canine,
# rodent...), whose text made FLUX draw the plain animal on four legs.
# The wereworm is just a worm and keeps the worm template.
WERE_FUR = {"wolf": "thick dark grey", "bear": "shaggy dark brown", "rat": "coarse greasy brown"}
WERE_EXTRA = {"rat": " and a long, bare, scaly rat's tail", "wolf": "", "bear": ""}
WERE = ("Half man and half {animal}, like a classic werewolf from the movies: a tall, "
        "hulking figure standing upright on two legs like a man, with the muscular "
        "body, arms and legs of a powerful man covered in {fur} fur, a snarling "
        "{animal}'s head, clawed hands and clawed feet{extra}.")


# Hydras: one shared body, plus one neck and head per number. The game text
# ("a 3-headed hydra with an extra head") named other numbers and FLUX lost
# count, so hydras get only this text: the body, a head layout FLUX can
# follow, the heads counted out, and one visible trait from the game text.
NUMBERS = ["", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
HYDRA_LAYOUT = {
    2: "parting into a V, one curving to the left and one to the right",
    3: "parting, one curving to the left, one rising straight up in the middle "
       "and one curving to the right",
}
HYDRA_FAN = ("spreading out in a wide, evenly spaced fan, every neck and head "
             "clearly separate")
HYDRA_TRAIT = {
    3: " Green venom drips from every mouth.",
    4: " Every head smoulders, with wisps of smoke curling from its nostrils.",
    5: " Every head breathes out pale green, steaming acid vapour.",
    6: " Its scales shimmer and blur faintly at the edges.",
    7: " Every head has large, glowing, hypnotic swirling eyes.",
    8: " Every head is gaunt and rotting, breathing dark, deathly mist.",
    9: " The middle head is much larger than the others, its mighty jaws wide "
       "open, breathing a cloud of fire.",
}
HYDRA = ("One single bulky, dragon-like reptile body with {colour} scales, standing "
         "on four thick legs, with a long heavy tail, seen from the front at a "
         "three-quarter angle. Where one neck would normally be, exactly {n} long, "
         "thick serpent necks grow together from the front of its chest, joined at "
         "the base like the stems of a bunch of flowers, then {layout}, each neck "
         "ending in its own snake-like head with open fanged jaws: {count}, {n} "
         "heads in total. Its back is smooth and plain.{trait} This is the {name}.")


def hydra(name, colour):
    """The whole prompt subject for an N-headed hydra."""
    import re
    m = re.match(r"(\d+)-headed", name)
    n = int(m.group(1)) if m else 3
    return HYDRA.format(colour=colour or "dark green", n=NUMBERS[n],
                        layout=HYDRA_LAYOUT.get(n, HYDRA_FAN),
                        count=", ".join(f"head {NUMBERS[i]}" for i in range(1, n + 1)),
                        trait=HYDRA_TRAIT.get(n, ""), name=name)


# Beholders: base "eye" also holds the plain floating eyes, which keep their
# own text; these are the ones with eyestalks. FLUX drew a plain eyeball or a
# tentacled blob, so each gets one shared body (a floating eyeball with a
# mouth and snail-like eyestalks), the stalk count and one trait.
BEHOLDERS = {
    "spectator": ("four", ""),
    "gauth": ("six", " A ring of tiny eyes circles its great central eye."),
    "beholder hive-mother": ("about ten", " She is huge and bloated, her skin "
                             "lumpy and swollen."),
    "undead beholder": ("about ten", " Its skin is dead and rotting, "
                        "its great central eye bloodshot, wreathed in swirling "
                        "black mist."),
    "beholder": ("about ten", ""),
    "omarax": ("about ten", " It is enormous and ancient, its hide scarred and "
               "wrinkled, its great central eye glaring with cold malice."),
}
BEHOLDER = ("Facing the viewer straight on and brightly lit from the front, so its "
            "great eye and toothy mouth are clearly visible in the light: "
            "a giant floating eyeball the size of a boulder: one round, fleshy "
            "{colour} ball hovering in mid-air, with one huge eye filling the front "
            "of the ball and a wide mouth full of sharp teeth just below it. From "
            "the top of its head sprout {n} thin, bendy eyestalks, like a snail's "
            "eye stalks, each one tipped with its own small eye.{trait} This is "
            "{name}.")


def beholder(name, colour):
    """The whole prompt subject for a beholder-type eye, or None."""
    lower = name.lower()
    for key, (n, trait) in BEHOLDERS.items():
        if key in lower:
            the = name if name[0].isupper() else "the " + name
            if key == "undead beholder":
                colour = "dead grey"
            return BEHOLDER.format(colour=colour or "mottled brown", n=n,
                                   trait=trait, name=the)
    return None


def describe(name, base):
    """The anatomy text for a monster, or None if its family has no template."""
    import re
    lower = " " + name.lower()
    were = re.search(r"were(wolf|wolves|bear|rat)", lower)
    if were:
        animal = {"wolves": "wolf"}.get(were.group(1), were.group(1))
        return WERE.format(animal=animal, fur=WERE_FUR[animal], extra=WERE_EXTRA[animal])
    for words, template in FAMILIES.get(base, []):
        if words is None or any(w in lower for w in words):
            break
    else:
        return None
    x = " ".join(w for w in re.split(r"[\s,]+", name.lower()) if w and w not in DROP)
    for key, look in ELEMENTS.items():
        if base in ("zephyr hound", "vortex", "elemental") and key in lower.split():
            x = look
            break
    heads = re.match(r"(\d+)-headed", name)
    words = ["", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
    return template.format(x=x, heads=words[int(heads.group(1))] if heads else "")

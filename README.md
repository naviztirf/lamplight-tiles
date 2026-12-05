# Lamplight

A 128x128 tileset for [Angband](https://github.com/angband/angband) 4.2.6.
It covers the whole game: monsters, characters, items, traps, terrain and
spell effects.

![A mage, an orc, a warg and a giant rodent in a torch-lit dungeon](images/cover.png)

## A note from Ivan

Way back in the mid 1990’s I was a tech support rep for a hard drive company,
spending my days on the phone with customers, helping them connect SCSI drives
to Macs. The job didn’t require my full brain, so I would entertain myself by
playing video games while waiting for the customer to follow my instructions,
a habit for which I was given multiple reprimands. Until I found Angband,
which I could play on my linux machine and no one ever thought it was a game
because of its ASCII art graphics. I had played Moria when I was younger, but
I found Angband to be a much richer experience. Over the years I still find
myself starting a new character and seeing how far I can get, and I’ve played
a lot with Shockbolt’s graphics. This year I had a strong desire to play with
new art, so with the help of AI and thousands of iterations later, I have
created this set. This project was just for myself, but works with vanilla
Angband 4.2.6 and is free to anyone to try it out. I hope you enjoy. -Ivan

## Installing

1. Download the zip from the [latest release](../../releases/latest) and
   close Angband.
2. Copy the `lamplight` folder and `list.txt` into Angband's `lib/tiles`
   folder, replacing the `list.txt` that is there.
3. Start Angband and load or make a character. When you can see the map,
   choose Lamplight from the Graphics menu. On Windows this is
   **Options > Graphics**.

The readme in the zip covers tile sizes, Macs, other tilesets and removal.

## Compatibility

- Made for Angband 4.2.6. Played on Windows with the official version.
- Not tested with the official Mac app. Unmodified 4.2.6 can crash while
  drawing tiles on macOS 26, with any tileset.
- Angband 4.2.6 has no appearance choice, so it shows the masculine
  character tiles. Feminine and non-binary tiles are included for the
  modified game they were made with.

## How it was made

The artwork was made with AI image generators, then picked one by one and
processed into tiles. Most of it was generated locally with Draw Things, using
Qwen-Image and FLUX.1 schnell. The catoblepas, cyclops and clay golem were
made with ChatGPT. The `pipeline` folder has the prompts and scripts, for
reference. They were written with Claude Code, and expect the author's own
folder layout, so they won't run as they are.

Shockbolt's tileset, by Raymond Gaustadnes, with tile conversion and placement
by Blue Baron, was the reference for how a complete Angband tileset is put
together. Lamplight contains none of Shockbolt's artwork.

## License

Lamplight is licensed under [Creative Commons Attribution 4.0
International](https://creativecommons.org/licenses/by/4.0/) (CC BY 4.0): you
may share and adapt it, including in other tilesets and games, as long as you
give credit, link to the license and say if you made changes. The full text is
in [LICENSE](LICENSE). Please credit it as:

> Lamplight by Ivan, https://github.com/naviztirf/lamplight-tiles

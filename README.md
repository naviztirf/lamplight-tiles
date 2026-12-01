# Lamplight

A 128x128 tileset for [Angband](https://github.com/angband/angband) 4.2.6.
It covers the whole game: monsters, characters, items, traps, terrain and
spell effects.

![A hippogriff, a half-troll warrior and a yeti](images/dungeon.png)

## Installing

1. Download the zip from [Releases](../../releases) and close Angband.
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

LAMPLIGHT 1.0
128x128 tiles for Angband 4.2.6
https://github.com/naviztirf/lamplight-tiles


A NOTE FROM IVAN

Way back in the mid 1990's I was a tech support rep for a hard drive
company, spending my days on the phone with customers, helping them
connect SCSI drives to Macs. The job didn't require my full brain, so I
would entertain myself by playing video games while waiting for the
customer to follow my instructions, a habit for which I was given
multiple reprimands. Until I found Angband, which I could play on my
linux machine and no one ever thought it was a game because of its ASCII
art graphics. I had played Moria when I was younger, but I found Angband
to be a much richer experience. Over the years I still find myself
starting a new character and seeing how far I can get, and I've played a
lot with Shockbolt's graphics. This year I had a strong desire to play
with new art, so with the help of AI and thousands of iterations later,
I have created this set. This project was just for myself, but works
with vanilla Angband 4.2.6 and is free to anyone to try it out. I hope
you enjoy. -Ivan


WHAT YOU NEED

  - Angband 4.2.6. Other versions are not supported.
    https://github.com/angband/angband/releases
  - About 35 MB of disk space, and about 130 MB of memory while playing.

Your saved characters are not affected.


INSTALLING

 1. Close Angband.
 2. Copy the "lamplight" folder and "list.txt" into Angband's lib/tiles
    folder, replacing the list.txt that is there.
 3. Start Angband and load or make a character. When you can see the
    map, choose Lamplight from the Graphics menu. (On Windows this is
    Options > Graphics. The tilesets are grey until the map is showing.)

On a Mac, lib/tiles is inside the app: Control-click Angband.app, choose
Show Package Contents, and open Contents/Resources/lib/tiles. This has
not been tested with the official Mac app. Unmodified Angband 4.2.6 can
also crash while drawing tiles on macOS 26, with any tileset.


TILE SIZE ON WINDOWS

For full-size tiles, tick Options > Graphics > Enable nice graphics. You
will see less of the map. To go back, untick it, choose Window > Reset
Layout, and choose Lamplight again.


OTHER TILESETS

The list.txt here has the six tilesets Angband comes with, plus
Lamplight. If you have added your own, keep your list.txt and put these
lines at the end of it, changing 7 to the next number if it is used:

    name:7:Lamplight
    directory:lamplight
    size:128:128:lamplight-128.png
    pref:graf-lamplight.prf
    extra:1:24:30

To remove Lamplight, choose another tileset, close Angband, delete the
lamplight folder and take those lines out of list.txt.


GOOD TO KNOW

Your character's picture follows race and class. Angband 4.2.6 has no
appearance or gender choice, so it shows the masculine pictures.


CREDITS

The artwork was made with AI image generators and then picked one by one
and processed into tiles. Most of it was generated locally with Draw
Things (Qwen-Image and FLUX.1 schnell). The catoblepas, cyclops and clay
golem were made with ChatGPT.

Shockbolt's tileset, by Raymond Gaustadnes, with tile conversion and
placement by Blue Baron, was the reference for how a complete Angband
tileset is put together. Lamplight contains none of Shockbolt's artwork.

Angband: https://rephial.org/


LICENSE

Lamplight is licensed under Creative Commons Attribution 4.0
International (CC BY 4.0): you may share and adapt it, including in
other tilesets and games, as long as you give credit, link to the
license and say if you made changes. The full text is in LICENSE.txt.

Please credit it as:
    Lamplight by Ivan, https://github.com/naviztirf/lamplight-tiles

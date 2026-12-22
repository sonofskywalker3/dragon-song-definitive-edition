# Dragon Song: Definitive Edition

**A fan patch that fixes "the worst RPG ever made."** Running no longer costs HP, every battle gives experience,
items, and silver, you pick your own targets, battles are faster, spells cost less MP, and the microphone
is gone.

**[Open the installer](https://sonofskywalker3.github.io/dragon-song-definitive-edition/)** (one web page that patches your own USA ROM in your browser, always the latest
version; see [How to play it](#how-to-play-it)). Pick **Classic**, which keeps the original story and dialogue
word for word, **Retold**, which adds the rewrite (still in progress), or **Custom**, your own mix of changes (see
[Which version to pick](#which-version-to-pick)).

<p align="center">
  <img src="docs/screenshots/battle-speeds.gif" alt="The same battle side by side on Normal, Fast, and Faster" width="776"><br>
  <em>The same battle on each battle speed: Normal (the original timing), Fast (the default), and Faster.</em>
</p>

<table>
  <tr>
    <th width="33%">Running costs no HP</th>
    <th width="33%">Experience, silver, and items from every battle</th>
    <th width="33%">Select goes straight to Save, and exits the menu from any screen</th>
  </tr>
  <tr>
    <td><img src="docs/screenshots/running.gif" alt="Jian walks, then runs through the Thieves' Woods; the party's HP stays the same" width="256"></td>
    <td><img src="docs/screenshots/rewards.gif" alt="Victory screen counts up EXP and silver, then lists the items received" width="256"></td>
    <td><img src="docs/screenshots/select-save.gif" alt="Select opens the Save screen from the field, and Select again goes back to the map" width="256"></td>
  </tr>
  <tr>
    <th>Pick your own targets</th>
    <th>Navigate towns and the world map with the D-pad</th>
    <th></th>
  </tr>
  <tr>
    <td><img src="docs/screenshots/battle-target-picker.png" alt="Enemy picker in battle, corners on the enemy" width="256"></td>
    <td><img src="docs/screenshots/town-menu-dpad.gif" alt="Picking a place in town with the D-pad" width="256"></td>
    <td></td>
  </tr>
</table>

This is an early beta (v0.1.12). A lot of the systems work is done, and more is coming as playtesting turns up
what still drags, such as trimming the fluff from enemy attack animations. Work on the story has started too:
better character development, smoother rough edges, and no more retcons or contradictions with Lunar 1 and 2.
Feedback is welcome in [Issues](../../issues).

A ROM hack of Lunar: Dragon Song (Nintendo DS, USA) that fixes the game's systems so that playing it feels
like Lunar 1 and 2 (Silver Star Story Complete and Eternal Blue Complete). The battle system stays the game's
own; everything around it is reworked. The design decisions are in [docs/design.md](docs/design.md), and
the state of every change, with how it was tested, is in [docs/status.md](docs/status.md).

## What it changes

The short version. Every change is listed in **[CHANGES.md](CHANGES.md)**, along with the version history, and
how each one was built and tested is in [docs/status.md](docs/status.md).

**Exploring**

- Running costs no HP: a timed dash with a short cooldown, like Eternal Blue.
- Walking and running are 50% faster than vanilla, and ramps and stairs no longer slow you down.
- Enemies come back when you leave an area, not on a timer, and blue chests are unlocked once every monster in the area
  is beaten.
- Healing statues heal more quickly and cure status.
- Clearing an area no longer recovers hp/mp.
- Town and world map menus work with the D-pad.

**Menus and text**

- Select opens the Save screen, and Select anywhere in the menu goes straight back to the map.
- Much faster menus.
- Hold A to make text print 3x faster. Still stops at transitions for another A press.
- Hold B to make text print 3x faster and auto-advance.
- The Start guidebook explains this version's rules.

**Battles**

- One battle mode: experience, items, and silver from every fight, and bosses give experience.
- You pick your own targets, and an attack is never wasted. With only one enemy in reach, Fight attacks it
  right away.
- Switch between three battle speeds by pressing R: Fast (the default), Faster, and Normal. Party attacks and the gaps between them are
  quicker, Auto switches to Faster, and a plank on the battle screen shows the speed.
- No microphone: hold L and R to run away.
- Sneakers and Clogs trade attack and price, so the first blue chest beats what the first town sells.
- Benched characters gain the same exp as the party, including before you meet them.
- Gear and items that are broken or stolen during battle are returned after you win.

**Spells and MP**

- Spells cost about 40% of their old MP, and Lucia and Flora learn them one level at a time.
- Jian, Gabryel, Rufus, and Flora learn skills by level: stat breaks, poison, blind, sleep, Rufus's orders
  that raise the party's stats, Flora's water binding, and a thrown stone from an animation the original never
  used. A cast that would do nothing is refused, with no MP spent.
- Spell lists are in the order the spells are learned.
- MP items restore a flat amount, and Mental Gum is sold in shops.

**Gad's Express**

- Delivery jobs grow with your journey, with a better-paying "future" job.

**Story** (Retold edition only)

- Under way: better character development, smoothing off the rough edges, and removing the retcons and
  contradictions with Lunar 1 and 2. So far: a new opening narration, retranslated from the Japanese release,
  and a new wake-up scene.

## Which version to pick

The installer offers three choices. Classic and Retold have every change to the systems, battles, menus, and
pacing above; they differ only in what the characters say.

- **Classic** (the default): the original story and dialogue, word for word, and the original opening scene for
  scene. Classic no longer skips to Lucia: as in the original, she waits at Fountain Square only after you have
  talked to Cherenkov and found Jack. The only text changes are plain errors put right (name tags fixed to match
  the job menu, and two lines that had their compass directions swapped), and the labels of changed controls
  and menus. Pick this if you liked the original's story or want to judge the
  gameplay fixes on their own.
- **Retold** (in progress): Classic plus the rewrite. So far that is a new opening narration retranslated from
  the Japanese, a new wake-up scene in which Jian walks out of the inn, and Lucia waiting at Fountain Square from
  the start; the rest of the game still has the original dialogue. The installer's "What has changed so far"
  lists every story, dialogue, and route change.
- **Custom**: every change is a switch, so you can keep the fixes and leave out, say, the new card system. It also has the extras that are off by default, such as Retold's party chat on Y.

The title screen seal says which edition you are playing: red for Classic, blue for Retold. Saves work across both editions and the original.

## How to play it

You need your own copy of Lunar: Dragon Song (USA). Releases contain the installer, never the game.

1. Check your ROM: SHA-1 `e5ac472b2a5de04215e54ab098c94247a88e1c08`. Other dumps or other regions will not
   work.
2. Open the installer at https://sonofskywalker3.github.io/dragon-song-definitive-edition/. It is always the latest version. To keep a copy, download
   `Dragon Song Definitive Edition vX.Y.Z installer.html` from the [releases](../../releases) page instead; it
   works straight from your downloads folder, but needs an internet connection to load the patcher.
3. Choose your ROM, pick Classic, Retold, or Custom, and build. Your patched `.nds` downloads; the ROM never
   leaves your computer. If you would rather keep a patch, tick "also save a .bps patch". The page counts visits and
   which version or changes people pick, with their country (in some countries the state or region), browser, and
   operating system, through [GoatCounter](https://www.goatcounter.com/help/privacy): no cookies, no stored IP addresses, and nothing from your
   ROM. Untick "Count my build" to leave your build out.
4. Play it in a DS emulator, or on a DSi or 3DS with TWiLight Menu++ (tested on a 3DS).

Start a **New Game** to see the new opening. Saves from the original game work, but a few changes (such as
the opening) only show in a new game.

## Credits and origin

This project started after watching i am a dot's video
[My Brief Obsession with the Worst RPG Ever Made](https://www.youtube.com/watch?v=g3ZHiycAYeQ) (2026),
whose closing list of fixes for Lunar: Dragon Song lines up closely with what this hack sets out to do.
Thanks for the reminder that this game deserved another look.

The skills everyone learns by level (new in v0.1.7) answer a comment by ThatGuyOnTheSpectrum on Shinky JRPGs'
video [Can a ROM Hack De-Suckify Lunar: Dragon Song?](https://www.youtube.com/watch?v=rtFWnvgGQUU), which pointed
out that the hack didn't help with each character's bare-bones learnset. Thanks for that push.

The silver balance was reworked after nf6429 reported on GitHub that battles paid too much. Thanks for playing
it closely enough to notice, and for saying so.

Lunar: Dragon Song was developed by Japan Art Media with Game Arts and published by Marvelous Interactive
(Japan), Ubisoft (North America), and Rising Star Games (Europe). This repository contains no game data;
you need your own copy of the game.

New and changed artwork, and how each piece was made (some of it with AI, because I'm not an artist), is
listed in [ART-SOURCES.md](ART-SOURCES.md). Replacements drawn by real artists are welcome, with full credit.

**Artists wanted: the Special list icons.** I wanted every ability in the battle Special list to have its own
icon, so the boxes are easy to tell apart at a glance, but I don't have the skill to make icons that look good.
The ones in this release are placeholders. If you'd like to collaborate, each icon is a 16 x 16 PNG in
[art/icons/](art/icons/), listed with what it should show in [ART-SOURCES.md](ART-SOURCES.md): replace one,
several, or the whole set, and you'll be credited in full.

## AI disclosure

I design and test this hack; the code is written with Claude Code (Anthropic) under my direction and checked by
me. The game's story, characters, and art are the original's.

The only AI-made art is the new artwork I need and can't make myself: I'm not an artist, and this is a free fan
project with no income, so I can't pay anyone to draw it. Every piece, down to palette swaps and small edits, is
listed with how it was made in [ART-SOURCES.md](ART-SOURCES.md). I'd be thrilled if anyone wants to draw
replacements: send them in, and they'll go in with full credit to you.

## License

The code in this repository is released under the [MIT License](LICENSE): use it, change it, and share it, keeping
the copyright notice. Lunar: Dragon Song and everything in it belong to their owners; that includes the game's own
art in the edited icons listed in [ART-SOURCES.md](ART-SOURCES.md), which the license does not cover.

## Building it yourself

You need your own copy of the game. This repo never contains the ROM or anything extracted from it.

1. Put the USA ROM at `rom/Lunar - Dragon Song (USA).nds`.
   Expected SHA-1: `e5ac472b2a5de04215e54ab098c94247a88e1c08`.
2. Download `dsd-windows-x86_64.exe` from [ds-decomp v0.12.1](https://github.com/AetiasHax/ds-decomp/releases)
   to `tools/dsd.exe`.
3. Extract the ROM:

   ```
   tools/dsd.exe rom extract -r "rom/Lunar - Dragon Song (USA).nds" -o extract
   ```

4. Build the patched ROM: the Classic edition is written to `build/dsde.nds`, the Retold edition to
   `build/dsde-retold.nds`:

   ```
   uv run python -m dsde.patches
   uv run python -m dsde.patches --edition retold
   ```

5. Make a release. One command writes `build/release/Dragon Song Definitive Edition vX.Y.Z installer.html` (a
   fresh pack in the page), checks that its Classic choice changes no dialogue beyond the name tags, and logs the
   SHA-1s of its Classic and Retold ROMs for the release notes:

   ```
   uv run python -m dsde.installer_web --release 0.1.12
   ```

   The Classic dialogue check on its own, for any build (it lists every changed script message and fails unless
   each is a name-tag fix):

   ```
   uv run python -m dsde.edition_check build/dsde_extract/files/script.dat --classic
   ```

   A patch for a single ROM: `uv run python -m dsde.bps create <original.nds> <patched.nds> <out.bps>`.

6. Put the release's page on the installer site (GitHub Pages serves the `gh-pages` branch's `index.html`):

   ```
   git worktree add .worktrees/gh-pages gh-pages
   cp "build/release/Dragon Song Definitive Edition vX.Y.Z installer.html" .worktrees/gh-pages/index.html
   git -C .worktrees/gh-pages commit -am "Installer page vX.Y.Z" && git -C .worktrees/gh-pages push
   ```

7. Edit the script. The script editor lists every line of dialogue (1,226 message boxes, the Y-button hints
   included) on story pages: a page is the play between two story events ("The package is stolen in the
   Thieves' Woods"), and it shows everything anyone can say, anywhere you can get to, in that stretch.
   Smaller things that change a line inside a page (talking to someone once, a puzzle step) are listed
   under it as steps, and a line that depends on one says so. Each
   line is in a box you can type in, with the original and a literal translation of the Japanese line beside it and a warning when a
   line is wider than the game's 30 characters. New party chats can be added per place, stretch of the story,
   and who is in the party. The events, their order, and their titles are in `src/dsde/script_events.py`.
   Double-click `script_editor/Script Editor.cmd`, or:

   ```
   uv run python -m dsde.script_editor            # --refresh after a new Retold build, --lan for another device
   ```

   What you type is saved as you go to `script_editor/edits.json`. Nothing in the game changes until those
   edits are applied to the Retold edition, which is a separate step.

An unmodified rebuild (`tools/dsd.exe rom build -c extract/config.yaml -o build/rebuild.nds`) matches the
original byte for byte except the secure area checksum at header offset 0x6C and the header CRC at 0x15E,
which need an ARM7 BIOS (`-7`) to recompute. Emulators ignore them.

For real hardware, put your own DS ARM7 BIOS dump (16 KB, for example from a DSi with dumpTool) at
`tools/bios7.bin` before running `uv run python -m dsde.patches` (or pass `--arm7-bios <path>`). The build
then passes it to dsd, which writes the secure area checksum. Our patched ROMs need this because the new
ITCM code makes the arm9 autoload table at 0x02000B00, inside the secure area, differ from the original.
Without it the checksum stays 0 (dsd recomputes the header CRC either way).
Checked 2026-10-06: with a good dump (CRC32 1280F0D5) an unmodified rebuild is byte-identical to the
original ROM, secure area checksum 0x1413 included.

Hardware notes: nds-bootstrap (TWiLight Menu++ on a DSi or 3DS) only puts code in ITCM for a few DSiWare
titles and has no fix patch for this game (ALNE), so our ITCM cave at 0x01FF8300 does not collide with it.
Code that does not fit in ITCM (party chat) goes in a block of main RAM the game never uses, 0x02340600 up to
0x02370000, copied there at boot as a third autoload ([docs/plan-memory.md](docs/plan-memory.md)). It stops
below 0x02370000, where nds-bootstrap's B4DS mode (DS flash carts) stages its own code during startup.
The patched ROM runs on a 3DS with TWiLight Menu++.

## Layout of the game

- `extract/arm9/arm9.bin`: all of the game code (about 690 KB, uncompressed, no overlays).
- `extract/files/*.dat`: packed data archives. Likely contents from the names:
  `btldata` (battle and enemy data), `script` and `evedata` (story text and events), `mapdata` (maps),
  `shoppack` (shops), `facedata` (portraits), `sound_data.sdat` (music and sound).

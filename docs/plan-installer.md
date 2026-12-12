# Plan: the custom installer (design for approval, 2026-11-26)

Approved build list point 8 (docs/plan-cards.md 8): a third download beside the Classic and Retold patches that
builds a patch from a list of switches. The story is one switch (all or none); every engine and gameplay change is
its own switch, as fine as Jeff's examples (HP drain while running; B in a town menu selecting Leave town);
dependencies switch on or grey out; the defaults equal the full release. Jeff hopes it replaces the two edition
patches in time. Built: section 5.

**Decided (Jeff, 2026-11-26): the linker route, and the project is MIT licensed** (LICENSE added). Keystone stays
a build tool on our side only; the installer ships no Keystone, so nothing in it is GPL. Questions 2 and 3 in
section 5 are still open.

## 1. Why the installer has to build, not combine

A patch cannot be cut into one piece per switch. The new code lives in one shared space (the ITCM cave), and each
piece's address depends on which other pieces are in; many pieces call each other or patch the same game code; the
data files (menus, icons, text) are compressed archives rebuilt as a whole. So the installer has to do what
`dsde.patches` does: lay out the chosen code, assemble it, patch the user's ROM, and rebuild it. Precomputing every
combination is out of the question with about 60 switches.

## 2. Platform: options

| | Windows app | Web page | Linker (Windows app or web page) |
|---|---|---|---|
| What it is | the existing Python build, bundled as one .exe (PyInstaller) with dsd.exe; a window with the switches | the same build run in the browser | we assemble each piece ahead of time with its address references marked; the installer only places the pieces, fills in the addresses, and patches |
| Work | small: a switch window and packaging | large: Python, Keystone, dsd, and Pillow in WebAssembly | medium: a relocation format, a small linker, and our own archive rebuild in place of dsd's |
| Runs on | Windows (Mac and Linux later, the same way) | anything with a browser | either |
| Licenses | bundles Keystone (GPL-2.0): the .exe must be offered under the GPL, with its source | bundles Keystone the same way | ships no Keystone: no GPL constraint |

- The repository has **no license file today**, so the GPL point needs a decision either way: release the
  installer (or the whole project) under the GPL, or take the linker route.
- dsd (ds-decomp) is MIT: bundling it needs only its notice.
- The output is a patched `.nds` from the player's own ROM (checked by SHA-1, as the README asks), plus an
  optional `.bps` of their choice so they can share settings without sharing a ROM.

## 3. The switches

The story is one switch: Retold's text edits, the walk-out opening and its narration, and the blue seal (with it
off, the seal is Classic's red). Everything else is engine and gameplay, one switch per change Jeff can name, built
into both editions alike. Defaults: all on (the full release), except party chat (off, as now). The title seal is
always on (it says which build this is), and so is the save glitch fix (fix-save-glitch: talking to Flora in the
Underground Tunnel after she leaves no longer locks Save for the rest of the game; Jeff, 2026-11-26: "just fix it"). Where a switch below needs a feature split, the split is real work; the
builder reports any line that cannot be separated cleanly instead of forcing it.

**Exploring (approved, Jeff, 2026-11-26)**

| # | Switch | Feature |
|---|---|---|
| 1 | No HP drain while running | no-run-hp-cost |
| 2 | Timed dash with cooldown (needs 1) | timed-run (needs 1) |
| 3 | Run gauge in the pocketwatch (needs 2) | pocketwatch (needs 2) |
| 4 | Walking and running 50% faster | walk-speed |
| 5 | No slowdown on ramps and stairs | no-ramp-slowdown |
| 6 | Enemies return when you enter an area, not on a timer | restock-on-entry, no-virtue-clock |
| 7 | Clearing an area no longer refills HP and MP | no-clear-refill |
| 8 | Healing statues work from any side, heal faster, and cure status | statue-any-side (with the cure and the camera from mp-economy) |
| 9 | D-pad in town and world map menus | town-menu-dpad |
| 10 | B in a town menu selects Leave town | town-menu-leave |
| 11 | The HUD stops pulsing | still-hud |

**Menus and text (12 to 19), Battles (20 to 36), Spells and skills (37 to 42), and Cards (43 to 45), Fixes and extras (46, 47), and the Retold story (48): every switch approved, Jeff, 2026-11-26; the rest proposed, for review group by group. Every switch gets a tooltip saying exactly what it does (Jeff).**

| # | Group | Switch | Feature |
|---|---|---|---|
| 12 | Menus and text | Select opens Save | menu-select-save (needs 14) |
| 13 | | Select leaves the menu from any screen | menu-select-exit |
| 14 | | Faster menus (shorter waits, fades, and key repeat) | menu-speed |
| 15 | | Hold A for fast text | text-hold-a |
| 16 | | Hold B for fast text and auto-advance | text-hold-b |
| 17 | | The guidebook explains this version's rules | guidebook (each rewritten page with its own switch) |
| 18 | | "Experience" in place of "Althena Conduct" | experience-name |
| 19 | | Name and typo fixes in the job menu and messages | text-fixes |
| 20 | Battles | Experience and items from every battle (one battle mode) | one-battle-mode |
| 21 | | Silver from battles | silver-drops |
| 22 | | Bosses give experience | boss-exp |
| 23 | | The reworked result screens | result-screens (the Silver line only with 21) |
| 24 | | Pick your own targets | manual-targeting |
| 25 | | Battle speeds with R (and their sign) | battle-speed |
| 26 | | Faster party actions | battle-pace, battle-flow |
| 27 | | Enemies die on their killing hit | kill-on-hit |
| 28 | | Faster enemy animations | enemy-sprite-speed |
| 29 | | Faster enemy spells | enemy-spell-speed |
| 30 | | Shorter enemy steps | enemy-quick-steps |
| 31 | | Hold L and R to run instead of the microphone (the sign follows) | hold-lr-to-run, mic-sign |
| 32 | | Broken and stolen gear returned after a win | gear-return |
| 33 | | Benched members gain experience | benched-exp |
| 34 | | A leaving member drops their gear | leave-drops-gear |
| 35 | | No curse penalty | no-curse-penalty |
| 36 | | Curse restricts healing (tooltip: while cursed, items don't heal Jian and healing magic heals him less; statues and revives still work) | curse-no-healing |
| 37 | Spells and skills | Spells cost about 40% of their MP | spell-costs |
| 38 | | MP items restore a flat amount | mp-items (with Mental Gum in shops) |
| 39 | | Healers learn spells by level | spell-levels |
| 40 | | Level-learned skills for Jian, Gabryel, Rufus, and Flora (needs 24) | skill-engine, skills (needs 24) |
| 41 | | Special list icons for every spell and skill (off: the blank boxes). Needs nothing: the icons are data; only the card entry's icon hook needs 43, and the build's REQUIRES entry naming skills goes | skill-icons |
| 42 | | Poison wears off after 2 to 4 turns | poison-turns |
| 43 | Cards | Dragon ring slot: a ring slot for every member, and a ring's Dragon Magic for whoever wears it | ring-slot |
| 44 | | Card system overhaul (tooltip, short: equip monster cards to use them in battle or power up skills; they recharge as you fight). The card slot, cards used from the Special list, power-ups, changed cards, boss passives and Morus's Steal, drops and recharge, and what each card does on the equip page; one switch (Jeff, 2026-11-26: too granular otherwise; nobody wants to equip a card without its text). Needs 24, not 40 (Jeff, 2026-11-28: the card overhaul without the new skills) | skill-engine, cards (needs 24) |
| 45 | | The bestiary (the System list's Bestiary plank) (needs 44) | bestiary (needs 44) |
| 46 | Fixes and extras | Gad's Express jobs grow with the journey | gad-express |
| 47 | | Retold party chat on Y (default off; the original game's think-aloud is party chat too, so the name says which) | party-chat |
| 48 | Story | Retold story: text edits, the intro sending Jian straight to Lucia (opening-flags; Jeff, 2026-11-26: it changes the story path, so Retold only, and the Classic build drops it), the walk-out opening and narration, the blue seal (needs 15 or 16, as the opening needs text-speed today) | text-edits, opening-flags, opening-run, opening-text, title-seal-retold |

**The Retold story switch's details panel** (approved, Jeff, 2026-11-26; in Jeff's voice, and the same paragraph goes
in the README's Story section; update it as the rewrite grows):

> **Retold story**
> I'm rewriting the game's dialogue to be truer to Lunar: The Silver Star and Lunar 2: Eternal Blue, the canon this
> story leads into. The rewrite rests on research into every earlier script of both games and the original Japanese
> of each, Dragon Song's included. It has only just begun: so far, a new opening narration retranslated from the
> Japanese and a new wake-up scene. More arrives with each release.
> Off: the original English dialogue, word for word.

**Found in the code (step 1 of the build, 2026-11-26).** The Feature column above is the split being built. What the
code showed beyond the approved list, and what was done:
- 3 does not need 6 (Jeff, 2026-11-26), but does nothing without it: while enemies return on the Virtue clock,
  the watch stays the clock, so a player racing it sees the time left (the gauge was only a use for a screen
  element the hack had made idle; Lunar 1 and 2 had no run gauge).
- 12 needs 14 (Jeff, 2026-11-26): without the faster menus the open-at-save shortcut sat black on the original
  menu's waits.
- 8 takes the statues' status cure and the dropped camera pan, which lived in mp-economy; Mental Gum at 1000 in
  shops goes with 38.
- 23's Silver line reads 21's amount: the line is built only when 21 is on.
- 26 to 30 read 25's speed setting, and 26's no wait for the sparkles reads 27's death timers: both live in a
  small shared piece built with any of 25 to 30. With 25 off the setting stays at Fast.
- 17's pages each follow their own switch, so the guidebook never describes a rule that is off.
- 44 does not need 42 (Jeff, 2026-11-26): without poison-turns no card enhances a poison skill (Shreeker is a
  plain card, cards_data.active_boosts) and the 10% strong poison is not built, so there is no whole-battle
  poison at 10%.
- 48 no longer needs 15 or 16: the opening's aside check gets its own hook when both are off.
- Hooks two or three switches share (12 to 14; 15, 16, and the opening; 32 and 33; 43 and 44) are built in one
  version per mix of those switches (`patching.Glue`, `features.GLUE`).

## 4. Dependencies

From `features.REQUIRES` (build order) and what each change needs to make sense:
- skill-engine (the Special list for everyone, the spell table entries, aiming, and the effects) needs
  manual-targeting; skills (the learn levels) and cards each need skill-engine, so cards can be built without the
  skills (Jeff, 2026-11-28). Then nobody learns a skill (glue `skills-unlearned`), and only the cards that
  enhance the healers' own spells (Namia, Shaitan, Vitra) enhance anything; the rest are basic for everyone; skill-icons needs nothing (its card hook is built only with
  cards).
- The timed dash needs no HP drain; the run gauge needs the timed dash.
- Card enhancement of poison (10% a turn) is built only with poison-turns (Jeff: no whole-battle poison at 10%).
- The opening's walk-out needs opening-flags.
- In the window a switch whose need is off is greyed out with the reason; switching a need off switches its
  dependents off.

## 5. Built (2026-11-26)

- **Switches**: `src/dsde/installer_switches.py`, the 48 switches with tooltips, features, needs, and defaults
  (the defaults build exactly the Retold edition's features). ALWAYS: title-seal, fix-save-glitch.
- **Pack** (our side, Keystone): `uv run python -m dsde.installer_pack` -> `build/installer/pack.json.gz`
  (about 140 KB): every feature and glue piece pre-assembled, with its address references (branch to a symbol,
  branch from cave code to a fixed address, symbol word, own-cave word) found by assembling each piece at two
  addresses and with two symbol tables. Data patches are BPS deltas from the bytes they replace, checked by SHA-1.
- **Engine** (pure Python, no Keystone, no dsd): `dsde.linker` (layout, relocation, arm9, ITCM, archives, exactly
  as `dsde.patching`), `dsde.ndsrom` (reads the ROM and writes it back in the original's layout; the original
  round-trips byte for byte; the secure area checksum is updated without the BIOS key, since only unencrypted
  bytes change), `dsde.installer` (command line: `uv run python -m dsde.installer ROM OUT [--off N ...] [--bps P]`).
- **Web page**: `uv run python -m dsde.installer_web` -> `build/installer/dsde-installer.html`, one file (about
  260 KB) from `installer/template.html`; it runs the same engine in the browser with Pyodide (loaded from its
  CDN), so the ROM never leaves the player's computer. Switches grouped, a ? tooltip on each, needs greyed with
  the reason, the Retold details panel, an optional .bps of the result.
- **Checked**: the default install equals a dsd build of the same features, the whole 32 MB file; 290 random
  switch mixes give the same arm9, ITCM, and archive entries as the build pipeline; installer-built ROMs boot and
  battle in the emulator (defaults, a mixed set, everything off); the page in Chrome builds the same ROM
  (same SHA-1) in about 5 seconds.
- **Counts** (2026-12-12; to the GoatCounter site `COUNTER_CODE` in installer_web.py; empty turns them off): a release page sends
  one image request when it opens ("v0.1.9 open") and one per build: "v0.1.9 build classic", "build retold", or
  "build custom off 43 44 on 48", the switches that differ from Classic. No script is loaded, no referrer is sent,
  and nothing about the ROM. The page says so under the Build button with a box to turn the build count off, and a
  browser with Global Privacy Control on sends nothing. Development builds never count. README's "How to
  play it" says so too; the first release with it must say so in its notes.
- **Main RAM caves** (2026-11-27, docs/plan-memory.md): a cave can live in the main RAM block, the arm9's third
  autoload (pack caves carry `"main": true`; `linker.build_main`; the installer appends the autoload). With party
  chat on, the install equals the dsd build in both editions (whole file, same SHA-1), and 400 random switch
  mixes, most with the block in use, give the same arm9, ITCM, and main block as the build pipeline.

## 6. Questions for Jeff, one at a time

1. Platform and license (section 2).
2. The switch list (section 3): which splits matter enough to build before the release.
3. Where it ships: answered (Jeff, 2026-11-28): the installer is the release, alone; no more patches. Its page
   offers Classic (the default), Retold (labeled in progress, with a report of its story, dialogue, and route
   changes so far, `installer_switches.RETOLD_REPORT`), and Custom (the switches).
   `uv run python -m dsde.installer_web --release X.Y.Z` writes the release file.

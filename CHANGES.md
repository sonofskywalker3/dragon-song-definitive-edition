# Changes

Every change Dragon Song: Definitive Edition makes to Lunar: Dragon Song (DS, USA), grouped by area, then the
version history. How each change was built and tested is in [docs/status.md](docs/status.md); the reasons behind
the design are in [docs/design.md](docs/design.md).

## Exploring

- **Running costs no HP.** Where enemies are about, press B to dash for about 3 seconds, then it cools down for
  about 3 seconds, like the Eternal Blue dash. A press starts the whole dash, so you can let go of B and keep
  running. Holding B runs once; press it again to run again. The run is ready again whenever you enter a new area
  and after every battle: a battle ends the dash, and you come out of it walking with a full gauge.
- **Run freely where it is safe.** In towns, in rooms with no enemies, and in any area once every enemy in it is
  beaten, running has no time limit and no cooldown.
- **The pocketwatch shows danger and the run.** The field screen's pocketwatch (the Virtue clock in the original)
  is open while the area still has enemies, and its hand is the run gauge: it sweeps around while you dash and
  winds back during the cooldown. It is closed in towns, in rooms with no enemies, and right after the battle that
  beats an area's last enemy, so going back for missed chests is quicker. Enemies return when you come back, and
  the watch opens again.
- **Walking and running are both 50% faster than the original.** Running was twice the walking speed and still is,
  so it is now 3 times the original walking speed. Scripted walks in cutscenes keep their original speed.
- **Ramps and stairs no longer slow you down.** On a slope you used to drop to less than half speed (walking 0.65
  pixels a frame instead of 1.5 in this hack). Diagonal input still follows the slope.
- **Enemies come back when you leave an area and return**, not on a timer. The Virtue clock is gone.
- **Blue chests stay locked until every monster in the area is beaten**, at your own pace. The monster count is
  below the pocketwatch. An opened blue chest stays open.
- **No HP and MP refill for clearing an area** (the original gave back 30%).
- **Healing statues heal more quickly.** They fully restore HP and MP, now also cure status (poison and the like),
  and no longer pan the camera over to the statue and back.
- **Healing statues work from any side.** Press A facing the statue from the front, either side, or behind it.
  The original only answered from in front of it.
- **The Underground Tunnel save glitch is fixed.** Talking to Flora twice there no longer locks out saving.
- **Town and world map menus work with the D-pad.** In a "Select place to go" menu, Up and Down pick a place,
  Left and Right switch tabs, and A goes there. Touch works as before, and the D-pad no longer drags the map
  icon around. The chosen place is framed by the same corner brackets as the selected option in the
  System menu.
- **B in a town menu picks the way out.** B (or the NO button) selects "Leave town", ready for A. In the
  original it went back to the place you had just left. The world map is unchanged.

## Menus and text

- **Select opens the Save screen** straight from the field. The menu fades in on the save screen without
  passing through the other menus; B goes back to the System menu as usual. Where saving is not allowed, Select
  opens the menu as X does.
- **Select anywhere in the menu drops straight back to the map.** It is ignored only while a save is being
  written.
- **Faster menus.** Opening a screen takes 11 frames instead of 42, going back 10 instead of 41, the fades into
  and out of the menu take 10 frames instead of 30, and a held key repeats after 12 frames, then every 4 (the
  original never repeated).
- **Faster text.** Hold A to type three times as fast (press A again to turn the page), or hold B to type as fast
  and turn the pages by itself.
- **The Adventure Guidebook (Start) describes this version:** running without an HP cost, saving with Select,
  battles, battle speeds, enemies, and blue chests, in the book's own lettering.
- **"Althena Conduct" is called "Experience"** on the status screen.
- **The field screen's icons hold still.** The Menu note, the party leader's portrait, and the party chat figures
  no longer pulse all the time.

## Battles

### Rewards

- **One battle mode.** The Combat / Virtue switch is gone: every battle gives experience, items, and silver.
- **Battles drop silver**: three quarters of each enemy's experience value (the quarter off is new in v0.1.12), counted at no more than 4 levels above its area's own
  level, so a party far above an area is not paid more and more for the same enemies (the cap is new in
  v0.1.11; thanks to nf6429 for the report that silver came in too fast). The victory screen counts your silver up from what you
  carried, as it counts each character's experience up from their total, and a second page lists the items received.
- **The first blue chest is worth opening.** Sneakers (sold in the first town) and Clogs (in the first blue chest
  and in Perit) trade attack and price: Sneakers are now attack 15 for 40 silver, Clogs attack 30 for 100. In the
  original you could buy the stronger pair before your first fight (new in v0.1.12; thanks to nf6429).
- **Bosses give experience** (in the original they gave almost none): about ten regular enemies' worth from the
  area they are fought in.
- **Characters out of the party earn the same experience as the party**, including characters who have not
  joined yet, so nobody falls behind.
- **Broken gear comes back after the battle**, and an item stolen by a thief is returned if you win.

### Targets

- **You pick targets** on the touch screen or with the D-pad, as in Lunar 1 and 2. The picker is laid out like the
  battlefield (back row on top), and its blue corners also frame the chosen enemy on the battle screen, so you
  can watch the enemies instead of the menu.
- **An attack is never wasted.** If your target dies before the hit lands, the attack moves to the next enemy.
- **Fight attacks right away when only one enemy is in reach.** Jian and Lucia only hit the front row, so in the
  first battles (one enemy in front, one flying behind) there is nothing to choose and the picker is skipped.
  With two or more enemies in reach, you pick.
- **Flying enemies drop into an empty front slot during an attack**, column by column, so Jian hits them in their
  new place instead of leaping up at them. Columns that were already empty when the action started refill after
  the action, as in the original.
- **Enemies die on the hit that kills them** (Fast and Faster). A combo that kills several enemies shows each one
  die as it falls, while the attacker moves on.

### Speed

- **Battle speed:** tap R to cycle **Fast** (the default), **Faster**, and **Normal** (the original timing).
  - Fast trims the waits: quicker moves and lunges, shorter kill flashes, damage numbers that do not hold up the
    next action, a quicker back-row refill, and faster intro and victory screens (the experience pour can always
    be skipped with A). The first temple battle takes 25 seconds on Fast, against 32 with the original game's
    own fast-forward held down and 38 without it.
  - Faster adds the original game's animation fast-forward on top.
- **The speed is shown on the battle screen.** A small plank under the status bar, above the wooden sign, reads
  NORMAL, FAST, or FASTER during command input and through the round.
- **Lucia, Gabryel, and Rufus attack faster** on Fast and Faster (Lucia's attack: 204 frames down to 76). Jian's
  combo is unchanged.
- **The next character no longer waits for a defeated enemy's sparkles** to finish (92 frames down to 16 between
  attackers), except after the last enemy, so the end of a battle plays as before.
- **Picking Auto switches the battle speed to Faster.** R still changes it.
- **Monsters attack faster on Fast.** Every enemy's turn is cut: the acting monster animates at the same speed
  as the party, its spell effects run faster, four hops become one, glides are shorter, and crouches and
  landings are trimmed. Monsters that sink into the ground and rise next to you (Dagon, Shaitan, Phantom, Ghoula,
  and Morus) sink and rise three times as fast. The swing, the hit, and the charge-up of every spell are kept whole, so nothing lands
  before you see it. A typical enemy turn went from 166 frames to 58 (the Ice Mongrel's eight-hop attack from
  339 to 58). Normal keeps the original timing.

### Controls

- **No microphone.** Run from a battle by holding L and R together for half a second on the command screen; the
  battle sign says HOLD L+R instead of MIC (it said L+R before v0.1.12; thanks to nf6429). L and R no longer fast-forward.

### Story mechanics

- **Jian's curse is a different curse.** He keeps his 3-hit combo. Instead, while cursed, healing items do
  nothing for him (they are not used up), and Lucia's healing magic restores him at half strength. Healing
  statues restore him fully. The curse breaks in the Zethos fight as before.

## Spells and MP

- **Spells cost about 40% of their old MP:** Healing Water 4 (was 10), Tender Rain 12 (30), Cure Water 4 (8),
  Divine Rain 16 (40), Miracle Tears 20 (50), and Escape 2 (5). Dragon Magic, Gale Cut, and Thunder Sword are
  unchanged.
- **Lucia and Flora learn their spells by level**, not all at once when their MP grows. Lucia: Healing Water at
  1, Cure Water 4, Escape 6, Tender Rain 8, Divine Rain 11, and Miracle Tears 13 (she used to have six spells by
  level 5). Flora: the first four at the same levels, Divine Rain at 20, and Miracle Tears at 32 (in the original
  she never learns it).
- **The healers no longer cast Quick, Grand Weapon, or Grand Shell.** Raising the party's stats is Rufus's job
  now (see Skills).
- **Spell lists are in the order the spells are learned**, in battle and on the field Magic page. A new spell
  goes at the end, so nothing you already have moves; an all-enemy or all-ally version takes the place of the
  single-target spell it replaces.
- **Mental Gum restores 20 MP and Mental Drop 50 MP**, instead of a small share of max MP. Mental Gum costs 1000
  silver and is sold in every item shop from the third town on; Mental Drop is still a rare reward.
- **A new game no longer starts with four Mental Gums** (new in v0.1.13; thanks to nf6429). At the new price they
  sold for 500 each, 2,000 silver before the first fight. Cheaper spells make up for them.

## Cards and rings

- **Every member has a ring slot and a card slot**, on the Item page's equip screen and on the Status page (which
  now scrolls with Up and Down to show them). Old saves move a dragon ring worn as an accessory to the ring slot.
- **Dragon Magic for whoever wears the ring.** A member wearing a dragon ring casts its spell from Special in their
  own pose, with the ring's effect on the enemies. Jian no longer needs the ring in an accessory slot.
- **Cards are used from Special**, not the Item command: the worn card shows in the list with its uses left out of
  its full uses (such as 19/20) and says what it does, each use takes 100 of its points and no MP, and a card at 0
  points stays in the bag. The battle Item command opens the item list directly.
- **Cards follow the skill rules**: one stage per stat change, a 70% chance for sleep, paralysis, or stone, and a
  pick that would change nothing is refused. See Skills for how a card enhances a matching skill.
- **The bestiary** (the System list's Bestiary plank) shows the cards you have found, with each card's level.
- **Custom can build the card overhaul without the new skills.** Then nobody learns a skill, Jian, Gabryel, and
  Rufus still use a worn card from Special, and every card works as its basic version, except that Namia, Shaitan,
  and Vitra still enhance Lucia's and Flora's own healing spells.

## Skills

Jian, Gabryel, Rufus, and Flora learn skills by level, in both editions. They are cast from Special for MP, like
spells; everyone's Special now opens a list. A skill on one enemy is aimed on the enemy grid, as Fight is.

- **A cast that would do nothing is refused before it happens.** If the enemy's stat is already lowered, it
  already has a status, or it is a boss that is immune, the name bar says "No effect!" and no MP is spent.
- **Highlighting an enemy in the grid shows what ails it** on the name bar: ATK or DEF with a down arrow for a
  lowered stat, and three letters for its status (Psn, Bld, Slp, Par).
- **Stat changes are one stage and last the battle.** Sleep, fear, and binding have a 70% chance and bosses
  are immune; poison and blind always land on regular monsters and 80% of the time on bosses.
- **Poison wears off** after 2 to 4 turns, on monsters and on the party, instead of lasting the whole battle.
- **All-enemy and all-ally versions replace the single-target ones** in the list when they are learned.
- **Every box in the Special list has an icon**: each skill and spell its own picture, Dragon Magic its ring, and
  a worn card its card. Cure Squall is renamed Cure Water, and Jian's water Dragon Magic, Loud Call, is renamed
  Crashing Wave. Where the icons come from is in [ART-SOURCES.md](ART-SOURCES.md).
- **A worn card enhances the skill it matches.** A member who knows the skill casts it enhanced while the card has
  the points: the MP plus 100 of the card's points (one target) or 200 (all targets), and an up arrow after the
  name on the name bar. Enhanced, a stat skill moves the stat two stages; sleep, fear, and binding always land on
  a regular monster; blind lasts 4 to 6 turns; poison takes 10% of max HP a turn instead of 5%; Tender Rain heals
  to full; Divine Rain restores 10% a turn instead of 5%; and Miracle Tears revives at full HP. Such a member is not
  offered the card itself; anyone else uses it on one picked target for 100 points.
- **Changed cards.** Insector (party damage up), Ochu (party damage taken down), and Kuntukapu (MP regen) last 2 to 4
  rounds instead of the whole battle. Hellbird fills one picked ally's MP instead of everyone's. Termite guards one
  picked ally: breaks and steals aimed at that member miss for the rest of the battle. A card's blind, silence
  (Phantom), or poison lands on a boss 80% of the time.
- **Boss cards.** The four dragon cards halve the damage their wearer takes from the dragon's element, and the
  Caucus card restores 3% of max HP each turn. With the Moran card, the wearer's attack has a 25% chance to lower
  the enemy's defense one stage; with the Orcus card, its attack. The Morus card gives its wearer **Steal**: no MP,
  one monster, a 50% chance to take one of the items it can drop (the rarer one 35% of the time), never a card,
  ring, or key item, once per monster each battle; "Stole <item>!" shows on the message line.
- **The Yeti card steals** from one picked monster (25%) instead of stopping enemy steals.
- **Getting and recharging cards.** The first battle you win against a kind of monster gives its card at full
  points, every time, no roll, listed with the items received; each later kill recharges that card by 100 points (up to its full value), whether it
  is worn or in the bag. Nothing is given for a battle you escape or lose. A monster's normal drop never lands on its
  card any more. Boss cards always drop.

| Who | Level | Skill | MP | What it does |
|---|---|---|---|---|
| Jian | 4 | Stone Throw | 3 | Throws a stone at one enemy in either row, from where he stands, for his normal attack damage |
| Jian | 9 | Weapon Break | 8 | Lowers one enemy's attack |
| Jian | 14 | Armor Break | 6 | Lowers one enemy's defense |
| Jian | 19 | Focus | 6 | His attacks never miss for the rest of the battle (the whole party's with the Bealzebub card) |
| Jian | 25 | Knockout Kick | 9 | Puts one enemy to sleep |
| Jian | 30 | War Breaker | 12 | Weapon Break on every enemy |
| Jian | 36 | Wall Breaker | 9 | Armor Break on every enemy |
| Gabryel | 1 | Double Strike | 5 | Claws one enemy in either row twice, two of her normal attack's blows |
| Gabryel | 13 | Venom Claw | 8 | Poisons one enemy |
| Gabryel | 17 | Blinding Swipe | 7 | Blinds one enemy |
| Gabryel | 21 | Feral Rage | 8 | Raises her own attack |
| Gabryel | 26 | Howl | 9 | Scares one enemy stiff: it loses its turns for a while |
| Gabryel | 31 | Venom Rain | 12 | Venom Claw on every enemy |
| Gabryel | 35 | Blinding Gale | 10 | Blinding Swipe on every enemy |
| Gabryel | 39 | Dread Roar | 13 | Howl on every enemy |
| Rufus | 1 | Rally | 6 | Raises one ally's attack |
| Rufus | 1 | Stand Fast | 6 | Raises one ally's defense |
| Rufus | 17 | Quick March | 5 | Raises one ally's speed |
| Rufus | 19 | Stratagem | 6 | Raises one ally's intelligence |
| Rufus | 36 to 42 | Battle Cry, Shield Wall, Forced March, War Council | 12, 12, 10, 12 | The same for the whole party |
| Flora | 16 | Water Bind | 9 | Binds one enemy in water: it loses its turns for a while |
| Flora | 28 | Binding Rain | 13 | Water Bind on every enemy |

Rufus leaves the party before level 36 in the original story, so his party-wide orders only come into play
if he returns.

## Party

- **Leaving characters leave their gear behind** in the inventory, so it is not lost with them.

## Gad's Express

- **Delivery jobs grow with your journey.** An office's rank starts at 1 and goes up by one with each new town
  you reach (not with deliveries made), and it only offers jobs whose items you can actually find by then.
- **One "future" job** among the offers, shown in red, asks for items from further ahead and pays 1.5 times as
  much.
- **Recipient names match.** Ten people had one name in the job menu and another in their own dialogue; both now
  use the name from the Japanese release.

## Story and text

Retold edition only, except the recipient names and the two swapped directions (both editions). The Classic edition's opening is the
original's, scene for scene.

- **A new opening narration**, retranslated from the Japanese release and checked against Lunar 1 and 2: the
  Dragonmaster is Althena's champion (not her servant), Althena is the source of the world's magic, and the
  Beastmen and Humans are set up as the Japanese has them, with the Beastmen in power and a peace that only holds
  while the two races keep apart.
- **A new wake-up.** Instead of Jian introducing himself to an empty room, Cherenkov shouts up the stairs to get
  him out of bed, and Jian walks out of the inn, his thoughts introducing him on the way. Each thought closes by
  itself as he reaches the next door.
- **Lucia is at Fountain Square** as soon as Jian is up. The original only put her there after you had talked
  to Cherenkov and then found Jack in his house, and nothing in the game points you to him. Both can still be
  talked to. This changes the story's path, so it is Retold only; the Classic edition keeps the original's.
- **Cherenkov's lobby line** points you to Fountain Square.
- The Y-button think-aloud no longer opens with a stray "Anyway...".
- **Two swapped directions put right, in both editions** (v0.1.12). Enos in Perit Village now says the Red Dragon is in
  the west and the Black Dragon in the east, and Janice in Rebric Village now says the right exit leads to the
  East Moto Rainforest and the left exit to the West Moto Rainforest. The English release had each pair the wrong
  way round; the Japanese release, the world map, and the party's own later lines all agree with the fix.

## Presentation

- **A "Definitive Edition" seal** on the title screen, red with CLASSIC or blue with RETOLD.

## Fixes

- A crash when an enemy was killed by a counterattack during its own attack (v0.1.3).
- The System list's "Quit Game" plank no longer stays on screen in Message Speed and on the Save screen, where
  it covered the play time (v0.1.11).
- On the enemy picker with four enemies in one row, touching PAGE no longer leaves the cursor on an empty cell
  where A did nothing (v0.1.11).
- After a card or ring is taken off, the equip box no longer keeps its icon on the worn line (v0.1.11).

## Version history

**Editions.** From v0.1.7 a release is one installer page with a Classic, a Retold, and a Custom choice (README,
"Which version to pick"); v0.1.6 had two patches. **Classic** has every
gameplay, interface, and pacing change and keeps the original story and dialogue word for word. **Retold** is
the Classic edition plus the rewrite: the new narration, the new wake-up, and the story work to come. Earlier
releases were a single patch with the rewritten opening, like today's Retold edition. (The editions were first
published as Engine and Story; the names changed the same day.)

### v0.1.13 (2026-12-22)

- A new game no longer starts with four Mental Gums. This hack raised their price to 1000, so they sold for 500 each:
  2,000 silver before the first fight, against a purse of 150
  ([issue 2](https://github.com/sonofskywalker3/dragon-song-definitive-edition/issues/2), reported by nf6429).

### v0.1.12 (2026-12-22)

- Battles pay a quarter less silver, bosses included, so income sits closer to Lunar 1's and 2's for this game's
  smaller party, its sold trophies, and its deliveries ([docs/plan-silver.md](docs/plan-silver.md)).
- New switch, "Fix equipment balance". Its first change: Sneakers and Clogs trade attack and price (Sneakers 15 for
  40 silver, Clogs 30 for 100), so the first blue chest beats what the first town sells
  ([issue 2](https://github.com/sonofskywalker3/dragon-song-definitive-edition/issues/2), reported by nf6429).
- The battle sign says HOLD L+R instead of L+R (same report).
- Two lines gave compass directions the wrong way round: Enos on the Red and Black Dragons, and Janice on the two
  Moto Rainforests. Fixed in both editions.

### v0.1.11 (2026-12-22)

- Silver balance: each enemy's silver is counted at no more than 4 levels above its area's own level, so a party
  far above an area no longer earns more and more from the same enemies. Experience is unchanged
  ([docs/plan-silver.md](docs/plan-silver.md);
  [issue 2](https://github.com/sonofskywalker3/dragon-song-definitive-edition/issues/2), reported by nf6429).
- Fixed the "Quit Game" plank staying on screen in Message Speed and on the Save screen, the enemy picker's PAGE
  tab leaving the cursor on an empty cell with four enemies in a row, and the equip box keeping a card's or ring's
  icon after it was taken off.

### v0.1.10 (2026-12-12)

- The installer page counts visits and which version or changes people pick (no cookies, no stored IP addresses, and
  nothing from your ROM), with a box to leave your build out.

### v0.1.9 (2026-12-12)

- Fixed the Bestiary showing garbage data before you have found any cards: it now stays closed until you have one, as
  the original's empty item lists do ([issue 2](https://github.com/sonofskywalker3/dragon-song-definitive-edition/issues/2),
  reported by nf6429).

### v0.1.8 (2026-11-29)

- Custom can build the card overhaul without the new skills (it used to need them).
- Monsters that sink into the ground and rise next to you (Dagon, Shaitan, Phantom, Ghoula, and Morus) sink and
  rise three times as fast on Fast and Faster, so their turns are about 40% shorter (Shaitan's from about 3.6
  seconds to 2).

### v0.1.7 (2026-11-28)

- **The card overhaul** (see Cards and rings, and Skills): a ring slot and a card slot for every member, Dragon
  Magic for whoever wears the ring, cards used from Special for points and recharged by fighting, cards that
  enhance matching skills, boss cards with passives, Steal, and the bestiary.
- **Releases are now one installer** in place of the two patches: a web page that patches your own ROM in your
  browser (the ROM never leaves your computer). Pick **Classic** (the default), **Retold** (marked in progress, with a
  list of what its rewrite has changed so far), or **Custom**, where every change is a switch, so you can keep the
  fixes and leave out the battle changes you do not want. Retold's party chat on Y is one of the switches (off by
  default). The page can still save a .bps patch of what it builds.
- Skills learned by level for Jian, Gabryel, Rufus, and Flora, in both editions (see Skills). Jian's Stone
  Throw uses his throwing animation and Gabryel's Double Strike her double claw, both in the original game but
  never used.
- Lucia and Flora each have their own spell levels; Flora learns Miracle Tears at 32. Neither healer casts
  Quick, Grand Weapon, or Grand Shell any more: those are Rufus's orders now.
- Spell lists are in learn order, and an all-target version takes its single-target spell's place.
- Highlighting an enemy in the grid shows its lowered stats and status on the name bar.
- An enemy you picked keeps the pick when it moves up to the front row before your turn comes (Fight and
  skills).
- The battle speed is shown on a plank under the status bar.
- B in a town menu selects "Leave town".
- A battle ends the dash and refills the run gauge, instead of freezing both until the battle is over.
- Classic plays the original intro path again: Lucia waits at Fountain Square only after Cherenkov and Jack, as
  in the original. The shortcut is Retold only.

### v0.1.6 (2026-10-09)

- Two editions, Classic and Retold. The Classic edition's opening is the original's, word for word and scene
  for scene; the Retold edition has the retranslated narration and the new wake-up. The title seal says CLASSIC
  on a red seal or RETOLD on a blue one.
- In both editions Lucia waits at Fountain Square as soon as Jian is up, with no detour to Cherenkov and Jack.
- Jian's curse is a different curse: healing items do nothing for him while cursed (and are not used up),
  Lucia's healing magic works on him at half strength, statues heal him fully, and he keeps his 3-hit combo.

- Dark Jian's copied Special is quicker on Fast too (218 frames down to 70); the spikes, the flinch, and the
  number are unchanged.

### v0.1.5 (2026-10-09)

- Monsters attack faster on Fast: every enemy turn is cut (median 166 frames to 58) while the swing, the hit,
  and the spell charge-up stay whole. The Ice Mongrel's eight hops are now one each way.
- The pocketwatch is open while enemies are about, and its hand is the run gauge. It closes right after the
  battle that beats an area's last enemy.
- Running has no time limit in towns, in rooms with no enemies, and in cleared areas.
- A press of B starts the whole dash; letting go no longer ends it early (so tapping B cannot be used to
  sprint forever either).
- The guidebook explains the pocketwatch, and its Heal panel says statues work from any side and cure status.

### v0.1.4 (2026-10-08)

- Town and world map menus frame the chosen place with the System menu's corner brackets.
- The victory screen's Silver line counts up from the silver you carried, like the experience lines.
- The Menu note, the portrait, and the party chat figures on the field screen hold still.
- Healing statues work from the sides and from behind, not only from the front.

### v0.1.3 (2026-10-08)

- Walking and running 50% faster than the original; no slowdown on ramps; the run is ready again in each new area.
- Healing statues heal more quickly, with no camera pan.
- Lucia is at Fountain Square without finding Jack first.
- Select opens the Save screen, and Select in the menu goes straight back to the map; faster menus.
- Town and world map menus work with the D-pad.
- Hold A or B for faster text; Jian's thoughts on the way out of the inn close by themselves.
- The Adventure Guidebook is rewritten; "Althena Conduct" is now "Experience".
- Flying enemies drop into empty front slots during an attack, and Jian no longer leaps up at them.
- Lucia, Gabryel, and Rufus attack faster, and the next character no longer waits for a defeated enemy's
  sparkles.
- Picking Auto switches to Faster; the top battle speed is now called Faster (it was Fastest).
- Lucia and Flora learn their spells by level.
- Fixed a crash when an enemy was killed by a counterattack during its own attack.

### v0.1.2 (2026-10-07)

- The target picker's blue corners also frame the chosen enemy on the battlefield.
- A "Definitive Edition" seal on the title screen.
- A smaller patch: changed game files are packed the way the game packs them.

### v0.1.1 (2026-10-07)

- The new opening narration, retranslated from the Japanese release.
- The reworked wake-up: Cherenkov's new lines, and Jian walks out of the inn on clean paths.
- The Y-button hint no longer opens with a stray "Anyway...".

### v0.1.0 (2026-10-06)

- First playable demo: running without an HP cost, faster walking, respawn on re-entry, blue chests that unlock
  once an area is cleared, statues that cure status, and the save glitch fixed.
- One battle mode with experience, items, and silver from every fight; boss experience; target picking;
  experience for benched characters; broken and stolen items returned; running with L+R; three battle speeds.
- Cheaper spells, flat MP items, and Mental Gum in shops.
- Gad's Express jobs that grow with the journey, a future job, and matching recipient names.

## Not changed yet

- The story and dialogue past the opening, including Gad's first package (planned next, Story edition).

# Silver balance

How much silver a battle pays, why, and the model behind it. Written 2026-12-21 after a player (nf6429, GitHub
issue 2) reported "you gain way too much gold per fight".

## The rule

- Each enemy beaten pays silver equal to its experience value at its own level, **or at 4 levels above the area's
  base level when it rolled higher** (`SILVER_LEVEL_CAP` in `src/dsde/features.py`, feature `silver-drops`).
- **The battle's total is then cut by a quarter** (`SILVER_CUT_SHIFT`, 2026-12-22; see "Party size and other income").
- A boss is fought at its area's level, so only the quarter comes off its silver.
- Before this rule a battle paid its whole experience pool, at whatever level the enemies rolled.

Why a cap and not a smaller number: enemy levels follow the party's (the party's highest level minus 0 to
level / 8, kept between the area's lowest and highest level), and an enemy's experience grows with its level. So
the more a player fought, the higher the party's level, the higher the enemies' level, and the more silver *each*
battle paid. Silver grew with the square of the fighting. A player who fights little was paid about right; a player
who clears every area was paid several times what the shops ask. Cutting the rate for everyone would have starved
the first and still flooded the second. The cap leaves a party at an area's level alone and stops the pay from
following a party that has out-leveled the area. Experience is not changed.

## The model

A simulation of a whole playthrough, built from the ROM's own tables and checked against the game:

- **Battles.** The formation builder (`func_0202b3f0`) ported exactly, with the game's level roll and experience
  curve, on the story's route through all 19 dungeon areas (maps, bosses, and who is in the party at each step).
  Check: 40 battles from a real save paid 3,090 silver and took the party from level 4 to 9; the model said
  3,350 (plus or minus 130) and level 9.
- **Other income.** Item drops sold at half price, silver chests (42,026 silver in six chests), the 64 equipment
  chests (worn when better, sold when not; 511,430 silver at shop prices), boss rewards, the gear of members who
  leave for good, trade-ins of old gear, and Gad's Express (one delivery per trip between two offices, at the
  mean fee for the towns reached: about 770 silver with two towns, about 4,900 with seven).
- **Spending.** At every shop visit each member buys the best upgrade they can use in each slot, trading in the
  old piece. Healing items: 75 silver per new dungeon early, 2,700 from Healriz on.
- **Four ways to play**, as multiples of an area's 5 to 7 battles per map: *light* (each map once, half of them
  again on the way back, no deliveries), *guide* (2 times and 0.75; this matches the levels a walkthrough reaches:
  10 at the Sasquatch, 25 at Elda Canyon), *typical* (3 and 1), and *thorough* (6 and 2, every optional map and
  blue chest).
- **Measures.** The share of wanted upgrades bought on first reaching each town, the kit worn at each boss (weapon
  and armor stats as a share of the best any shop reached so far sells), and silver left at the end.
- **Yardstick.** Lunar: Silver Star Story Complete, from walkthroughs: a guide-paced player fights about 160 to 260
  battles before the last gear shop and affords about 70% of the upgrades offered, 55 to 85% per stop. The game
  expects you to choose whom to gear.

Where silver comes from under the old rule: battles 76 to 88%, trade-ins 3 to 14%, sold drops 3 to 5%, chest gear
sold 2 to 3%, chest silver 1 to 2%, deliveries about 1%.

## Results

Upgrades bought on first arrival, all towns together, and silver left after the last battle:

| Way to play | Battles | Old rule | Cap of 4 (built) | Cap of 4 and 3/4 pay | Cap of 4, 0.6 pay from the Underground Tunnel on |
| --- | --- | --- | --- | --- | --- |
| Light | 173 | 18%, 111,000 | 17%, 107,000 | 11%, 81,000 | 11%, 64,000 |
| Guide | 336 | 66%, 488,000 | 61%, 402,000 | 44%, 227,000 | 39%, 143,000 |
| Typical | 512 | 93%, 1,144,000 | 91%, 809,000 | 78%, 555,000 | 72%, 416,000 |
| Thorough | 1,098 | 99%, 3,685,000 | 99%, 2,171,000 | 96%, 1,634,000 | 99%, 1,369,000 |

Kit worn by the guide-paced player at each boss (Sasquatch, Armored Boar, Gronk, Caucus, Red, White, Black, and
Blue Dragons, Gideon): old rule 40, 80, 66, 86, 90, 90, 100, 94, 100%; cap of 4: 41, 80, 65, 83, 88, 88, 100, 93,
100%. With no battle silver at all (the original game): 35, 40, 36, 53, 83, 83, 72, 66, 72%.

Reading it:

- The guide-paced player was already close to the Lunar yardstick (66% against about 70%), so the base rate stays.
- The cap takes 29% off the typical player's surplus and 41% off the thorough player's, and takes almost nothing
  from anyone's kit at a boss.
- Most of what is left over is earned where there is nothing to buy: nine dungeons lie between the shops of Lind
  and Noapeace, and four come after the last gear shop (Rebric). A lower rate there (last column) trims the
  surplus further but leaves the guide-paced player short at Noapeace and Rebric. More things worth buying late
  would do more than a lower rate; not built.
- Perit and Port Olbeage come after very few battles, so nobody but a thorough player can buy much there (3 to
  35%) under any rule tried. Their prices, not the silver rate, are the lever.

## Party size and other income (2026-12-22: 3/4 pay built)

The Lunar yardstick counts battle and chest silver against every upgrade for the party of four or five. The table
sets this game beside it with the party that is really there (two or three), for the guide-paced player. "All" adds
sold trophies, boss loot, deliveries (one per trip), and spare chest gear sold.

| Income over upgrade cost so far | Battles and chests, now | All, now | All, at 3/4 battle pay |
| --- | --- | --- | --- |
| Healriz, first visit | 0.56 | 0.70 | 0.56 |
| Port Olbeage, second visit | 0.65 | 0.84 | 0.68 |
| Lind | 0.50 | 0.64 | 0.52 |
| Noapeace, first visit | 0.90 | 1.07 | 0.86 |
| Rebric, first visit | 0.55 | 0.65 | 0.52 |
| Rebric, second visit | 0.80 | 0.92 | 0.72 |

Lunar: 0.55 to 0.86 after the first island, 0.73 at the last shop. A smaller party does not make this game cheaper,
because each member's gear costs more battles here (14 to 40 per town in the middle of the game, against 8 to 22).
The other income does: with it the guide-paced player passes Lunar's range from Noapeace on, and 3/4 pay brings the
whole back near it. Built in both editions.

**Retold may need more silver later.** Once any of the five can be called into the party, a player has to equip
whoever they may want to use, so upgrades cost more in all. Run the model again with the real party rules then; the
cut can be made smaller or dropped in Retold alone. The installer keeps one silver switch, "Silver from battles":
the amount is part of it, never a choice of its own. Gear stats and prices are a separate switch, "Fix equipment
balance" (`equipment-balance`): so far the Sneakers and Clogs swap; more is decided as playtesting reaches each town.

## Limits of the model

- It did not count selling what a new game starts with. The four Mental Gums sold for 500 each (half the new price of
  1000), 2,000 silver at the first shop; nf6429 found it. A new game no longer has them. The five in chests still sell
  for 500 each, as a Star Light does in Lunar 1.
- Which maps of a dungeon are on the way and which are optional is read from the door graph, not from play.
- The four ways to play are definitions, not measurements.
- Healing-item spending is assumed. Accessories (Leephon, 5,000 to 12,000 each) and cards are not bought.
- Deliveries are one per trip at mean fees; a player who farms them earns more.

## Test

Since the quarter cut the two battles below pay 87 and 156 (150 to 237 to 393), on Classic and Retold; the amounts
in the text are from before it.

`emu/plans/test_silver_rule.plan` (run with `--save`): Delrich Temple (base level 4), four Ticks. Jian at level
index 0: Ticks at level 4, pool 116, silver 150 to 266. Jian pinned to level index 18: Ticks at level 16 to 18,
pool 397, silver 266 to 474 (4 x 52, the Tick's experience at level 8). Same numbers on Classic, Retold, and an
installer-built ROM. Forty battles from a level 4 save in the Thieves' Woods (base level 0): every battle paid
exactly its enemies' experience at level 4 at most, 2,132 silver in all against 3,090 before the rule.
`boss_sasquatch` still pays the boss's pool (489), and `test_result_silver1` its 101.

The victory screen's Silver line counts up in step with the experience (silver shown = purse less the battle's
silver times the share of the pool not yet poured), since the two amounts can now differ: in the second battle
above the shots `sr_pour2_*` show Jian 232, 316, 484 beside Silver 266, 289, 333. `test_result_purse_countup`
and `test_result_silver3` pay and end as before.

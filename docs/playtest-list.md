# 3DS playtest list (written 2026-12-21, after the emulator bug hunt)

What the emulator could not settle, most likely trouble first. Everything here was driven in BizHawk and looked
right; the 3DS is where timing, memory, and long play differ. The two fixes below are on branch `bug-hunt`, not in
v0.1.10: build from that branch (`uv run python -m dsde.patches`, and `--edition retold`) to test them.

## Try first

1. **A long sitting with cards and skills.** Play an hour or more without resetting: battles, menu, save, more
   battles. The only crash ever reported (playtest item 18, the counter kill) was 3DS-only and came from memory
   written out of bounds, which the emulator tolerates. In the emulator, 132 battles in a row left the heap
   unchanged, and the counter kill was reproduced without trouble; the 3DS is the real test.
2. **Counter Prototype on Jian from the start.** Let weak enemies hit him until a counter kills one during its own
   attack, on Fast and with a skill queued (Weapon Break from level 9). This is the old crash.
3. **The enemy picker with a full row.** A fight with four enemies in one row and one or two in the other (the
   temple's Tick packs): Right to the fourth enemy on page 2, and touch PAGE with the cursor on each row. Fixed on
   the branch: before, PAGE could leave the cursor on nothing and A did nothing.
4. **System list.** X, System, then Message Speed and Save, and Select-to-save from the field: no "Quit Game" plank
   may stay on screen (fixed on the branch; in v0.1.7 to v0.1.10 it covered the play time on the Save screen).
   Then Quit Game itself, back to the title, and Continue.
5. **Taking a card or ring off.** Items, Cards (or Accessories for a dragon ring), A on the worn one: the worn
   line should show the black square of an empty slot, not the old icon.
6. **Silver per battle.** A kill now pays three quarters of its experience value, at no more than 4 levels above the area's own
   level ([plan-silver.md](plan-silver.md)). Go back to an early area with a strong party (the Thieves' Woods or
   the Delrich Temple): a battle should pay clearly less silver than the experience it gives, and the Silver line
   should still count up alongside the experience and finish with it. In an area at your own level the silver
   should be about three quarters of the experience. The first area is the place to watch for too little. Note how the purse feels at each new shop: what you could and could not afford.

## Worth a look while playing

7. **A picked enemy that dies first.** Queue a skill or a card on an enemy another member kills earlier in the
   round: the cast should move to another enemy, or be dropped with no MP or points spent when none is left.
8. **Status cards.** A second poison or blind on the same enemy is refused with "No effect!" and costs nothing.
9. **Blue chests.** Clear a room, leave without opening its blue chest, come back: it is locked again until the
   restocked enemies are beaten (intended).
10. **A story leave with a card and a ring worn.** When a member leaves the party, their card and ring should be
   back in the bag. Driven in the emulator only by forcing the leave, never through the story.
11. **Bosses reached through the story.** Every boss fight in the emulator was forced from the field. EXP and
   silver were right there (Gronk in the Cathedral: 1196); the scripted lead-in and the return to the scene after
   the result pages were never seen with the card and skill features on.
12. **Three-member parties.** Flora's Great Bow and multi-hit attacks with three members, and Rufus's picker with
    a knocked-out ally, were not driven.

## Not driven at all

- Shaitan's basic card on an ally, a card's blind or poison missing a boss, Phantom on a boss, Moran's missed roll.
- Gad's delivery and quit fee, the Magic Booster.
- Anything past the first hours of the story on the current build: the soaks used the temple, the Thieves' Woods,
  and forced formations of every regular species.

## Questions waiting on Jeff

- Answered 2026-12-21: an unopened blue chest locking again after a restock stays as it is, and the worn line
  shows the black square after a card or ring is taken off.
- A player (GitHub issue 2) found silver per fight far too high. A level cap on the pay is built (item 6). Open:
  whether the late game needs more to buy, and whether Perit's and Port Olbeage's prices should come down.

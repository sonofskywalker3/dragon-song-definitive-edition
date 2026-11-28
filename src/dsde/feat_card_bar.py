"""What the card entry shows in the battle Special list (docs/plan-cards.md 11.19).

The name bar shows the card's uses left out of its full uses ("Quetzalcoatl 19/20"), and the description line shows
what the worn card does: its own item description, the text the Cards equip page shows (card_text.py).

- Number: the name bar's spell case draws the cost with `bl func_02045208` (0x02044E98; r0 the window tilemap,
  r1 the last column, r2 the row, r3 the value, [sp] the palette). cave_card_bar (feat_card_use.py) has already put
  the uses left in r3; for the card spell, cave_card_bar_draw draws the full uses at the last column, a slash
  (code 0x2F, a glyph of the battle font), and the uses left before it.
- Description: func_02044fec reads a 61-byte record at `base + id * 0x3D`. With the spell list up (menu +0x84 not
  0) the base is the spell descriptions' ([0x020B8710]); the item descriptions are loaded for the battle too
  ([0x020B871C], sysmenupack entry 58 + 0x346). For the card spell, cave_card_desc points it at the worn card's
  record in the item descriptions.
"""

from dsde.cards_common import (
    CARD_FULL,
    CARD_FULL_SIZE,
    CARD_SLOT,
    CHAR_RECORD_SIZE,
    CHAR_RECORDS,
    EQUIP_OFFSET,
    FIRST_CARD,
    POINTS_PER_USE,
)
from dsde.patching import CaveCode
from dsde.skills_cards import CARD_SPELL
from dsde.skills_common import hook

MENU = 0x020B8800
MENU_SPELL_LIST = 0x84  # not 0 while the spell list is up
MENU_DESC_ID = 0x8C  # u16: the highlighted entry's id
MENU_BAR_ID = 0x94
MENU_BAR_MEMBER = 0x9C  # a battler index
BATTLERS_PTR = 0x020B8640
BATTLER_SIZE = 0x12C
BATTLER_RECORD = 0x10
RECORDS_PTR = 0x020B8620
RECORD_SIZE = 0x6C
RECORD_CHARACTER = 4
ITEM_DESCRIPTIONS = (
    0x020B871C  # the item description records' base, loaded for the battle
)
DESCRIPTION_RECORD = 0x3D
DESC_BASE_SET = (
    0x02045048  # func_02044fec after the record pointer (sb) is set: `mov r7, #0`
)
DESC_BASE_WORD = 0xE3A07000
BAR_DRAW = 0x02044E98  # the name bar's spell case: `bl func_02045208` (the cost)
BAR_DRAW_WORD = 0xEB0000DA
DRAW_NUMBER = 0x02045208
DRAW_TEXT = 0x02045114
SLASH = 0x2F  # the battle font's "/"
END = 0xFF
TWO_DIGITS = 10

# r0 = nothing -> r0 = the item id in the card slot of the member the menu is for. Keeps r1 to r3.
MENU_CARD_ASM = f"""
    push  {{r1, r2, lr}}
    ldr   r0, mc_menu
    ldr   r0, [r0, #{MENU_BAR_MEMBER:#x}]
    ldr   r1, mc_battlers
    ldr   r1, [r1]
    mov   r2, #{BATTLER_SIZE:#x}
    mla   r1, r0, r2, r1
    ldr   r1, [r1, #{BATTLER_RECORD:#x}]
    ldr   r0, mc_records
    ldr   r0, [r0]
    mov   r2, #{RECORD_SIZE:#x}
    mla   r0, r1, r2, r0
    ldr   r0, [r0, #{RECORD_CHARACTER}]
    ldr   r1, mc_slots
    mov   r2, #{CHAR_RECORD_SIZE:#x}
    mla   r1, r0, r2, r1
    ldrh  r0, [r1, #{CARD_SLOT * 2}]
    pop   {{r1, r2, pc}}
mc_menu:
    .word {MENU:#x}
mc_battlers:
    .word {BATTLERS_PTR:#x}
mc_records:
    .word {RECORDS_PTR:#x}
mc_slots:
    .word {CHAR_RECORDS + EQUIP_OFFSET:#x}
"""

# In place of `mov r7, #0` in func_02044fec (sb = the record): for the card spell in the spell list, the worn
# card's item description. r0 to r3 are free here.
DESC_ASM = f"""
    mov   r7, #0
    ldr   r0, cd_menu
    ldr   r1, [r0, #{MENU_SPELL_LIST:#x}]
    cmp   r1, #0
    bxeq  lr
    ldrh  r1, [r0, #{MENU_DESC_ID:#x}]
    cmp   r1, #{CARD_SPELL}
    bxne  lr
    push  {{lr}}
    bl    ${{cave_card_menu_card}}
    ldr   r1, cd_items
    ldr   r1, [r1]
    mov   r2, #{DESCRIPTION_RECORD:#x}
    mla   r9, r0, r2, r1
    pop   {{pc}}
cd_menu:
    .word {MENU:#x}
cd_items:
    .word {ITEM_DESCRIPTIONS:#x}
"""

# In place of `bl func_02045208` for the name bar's number: for the card spell, "left/full" ending at the last
# column (r3 = the uses left, from cave_card_bar); anything else goes on to func_02045208 as before.
DRAW_ASM = f"""
    ldr   ip, bd_menu
    ldr   ip, [ip, #{MENU_BAR_ID:#x}]
    cmp   ip, #{CARD_SPELL}
    bne   {DRAW_NUMBER:#x}
    push  {{r4-r8, lr}}
    ldr   r8, [sp, #24]
    sub   sp, sp, #8
    str   r8, [sp]
    mov   r4, r0
    mov   r5, r1
    mov   r6, r2
    mov   r7, r3
    bl    ${{cave_card_menu_card}}
    sub   r0, r0, #{FIRST_CARD:#x}
    ldr   r1, bd_full
    mov   r2, #{CARD_FULL_SIZE}
    mla   r1, r0, r2, r1
    ldrh  r1, [r1]
    mov   r8, #0
bd_divide:
    cmp   r1, #{POINTS_PER_USE}
    subge r1, r1, #{POINTS_PER_USE}
    addge r8, r8, #1
    bge   bd_divide
    mov   r0, r4
    mov   r1, r5
    mov   r2, r6
    mov   r3, r8
    bl    {DRAW_NUMBER:#x}
    sub   r5, r5, #1
    cmp   r8, #{TWO_DIGITS}
    subge r5, r5, #1
    mov   r0, r4
    mov   r1, r5
    mov   r2, r6
    adr   r3, bd_slash
    bl    {DRAW_TEXT:#x}
    sub   r1, r5, #1
    mov   r0, r4
    mov   r2, r6
    mov   r3, r7
    bl    {DRAW_NUMBER:#x}
    add   sp, sp, #8
    pop   {{r4-r8, pc}}
bd_menu:
    .word {MENU:#x}
bd_full:
    .word {CARD_FULL:#x}
bd_slash:
    .byte {SLASH:#x}, {END:#x}
    .align 2
"""


def bar_patches() -> tuple:
    return (
        CaveCode(
            "cave_card_menu_card",
            MENU_CARD_ASM,
            "the card the Special list is for",
            main=True,
        ),
        CaveCode("cave_card_desc", DESC_ASM, "the card entry's description", main=True),
        hook(
            DESC_BASE_SET,
            DESC_BASE_WORD,
            "bl ${cave_card_desc}",
            "the card entry's description",
        ),
        CaveCode(
            "cave_card_bar_draw", DRAW_ASM, "the card's uses left/full", main=True
        ),
        hook(
            BAR_DRAW,
            BAR_DRAW_WORD,
            "bl ${cave_card_bar_draw}",
            "the card's uses left/full",
        ),
    )

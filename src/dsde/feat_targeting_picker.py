"""The enemy picker for manual targeting: the battle menu's list page laid out like the battle.

Page 4 (the item list) shows six cells per page in three columns of two: cell 2c is column c's top
row, cell 2c + 1 its bottom row. Back-row enemies (battlers 4..7, high on the screen) fill the top
row and front-row enemies (battlers 8..11) the bottom row, each left to right as on screen, so a
column holds the n-th enemy of each row. The Blue Dragon's summons are labelled "Bubble"
(feat_targeting_names.py). Cells with no enemy are holes: their button is removed
after the game builds the rows, and our own D-pad handler steps over them.
"""

from dsde.feat_targeting_keys import KEYS_ASM
from dsde.feat_targeting_menu import DISPATCH_ASM, OPEN_ASM
from dsde.feat_targeting_names import NAME_PATCHES, SUMMON_CARD, SUMMON_ROW
from dsde.patching import AsmPatch, CaveCode, DataPatch, Patch
from dsde.targeting_consts import (
    BATTLER_SIZE,
    BATTLERS_PTR,
    BUILD_ROWS,
    BUILD_ROWS_CALLS,
    BUTTON_SIZE,
    BUTTONS_PTR,
    CARD_ITEM_BASE,
    CHAR_ID,
    FIGHT_JUMP_ENTRY,
    FIRST_ROW_BUTTON,
    GRID_BOTTOM,
    GRID_TOP,
    HOLE,
    LIST_ROWS,
    MAX_ENTRIES,
    MENU,
    MENU_BUTTON_CALL,
    MENU_COUNT,
    MENU_FIRST_SHOWN,
    MENU_IDS,
    MENU_KEYS_CALL,
    MENU_PAGE,
    PAGE_LIST,
    PAGE_TAB_BUILD_CALL,
    ROWS_ANY,
    ROWS_BACK,
    ROWS_FRONT,
    SPECIES_OF,
    STATE_FIRST,
    STATE_MAP,
    STATE_MODE,
)

# r0 = rows filter (ROWS_BACK or ROWS_FRONT), r1 = grid row (0 top, 1 bottom) -> r0 = enemies
# placed. Puts each reachable living enemy of that row, in list order, in the next column.
ROW_ASM = f"""
    push  {{r4-r8, lr}}
    mov   r5, r0
    mov   r6, r1
    mvn   r4, #0
    mov   r7, #0
row_loop:
    mov   r0, r4
    mov   r1, r5
    bl    ${{cave_tgt_after}}
    cmp   r0, #0
    blt   row_done
    mov   r4, r0
    add   r8, r6, r7, lsl #1
    ldr   r1, row_state
    add   r1, r1, #{STATE_MAP}
    strb  r0, [r1, r8]
    ldr   r1, row_battlers
    ldr   r1, [r1]
    mov   r2, #{BATTLER_SIZE:#x}
    mla   r0, r2, r0, r1
    ldr   r0, [r0, #{CHAR_ID:#x}]
    cmp   r0, #{SUMMON_ROW}
    moveq r0, #{SUMMON_CARD:#x}
    beq   row_card
    bl    {SPECIES_OF:#x}
    add   r0, r0, #{CARD_ITEM_BASE:#x}
row_card:
    ldr   r1, row_menu
    add   r1, r1, #{MENU_IDS:#x}
    mov   r2, r8, lsl #1
    strh  r0, [r1, r2]
    add   r7, r7, #1
    b     row_loop
row_done:
    mov   r0, r7
    pop   {{r4-r8, pc}}
row_state:
    .word ${{cave_tgt_state}}
row_battlers:
    .word {BATTLERS_PTR:#x}
row_menu:
    .word {MENU:#x}
"""

# r0 = rows the member reaches -> r0 = enemies listed. Fills the grid (ids, count, map, first
# real entry). If nobody is in reach, lists every living enemy.
FILL_ASM = f"""
    push  {{r4-r6, lr}}
    mov   r4, r0
fill_retry:
    ldr   r1, fill_state
    mvn   r0, #0
    str   r0, [r1, #{STATE_MAP}]
    str   r0, [r1, #{STATE_MAP + 4}]
    ldr   r1, fill_menu
    add   r1, r1, #{MENU_IDS:#x}
    mov   r2, #{CARD_ITEM_BASE:#x}
    orr   r2, r2, r2, lsl #16
    mov   r3, #{MAX_ENTRIES // 2}
fill_clear:
    str   r2, [r1], #4
    subs  r3, r3, #1
    bne   fill_clear
    mov   r5, #0
    cmp   r4, #{ROWS_ANY}
    bne   fill_front
    mov   r0, #{ROWS_BACK}
    mov   r1, #{GRID_TOP}
    bl    ${{cave_tgt_row}}
    mov   r5, r0
fill_front:
    mov   r0, #{ROWS_FRONT}
    mov   r1, #{GRID_BOTTOM}
    bl    ${{cave_tgt_row}}
    mov   r6, r0
    adds  r0, r5, r6
    bne   fill_out
    cmp   r4, #{ROWS_ANY}
    movne r4, #{ROWS_ANY}
    bne   fill_retry
fill_out:
    cmp   r5, r6
    movge r1, r5
    movlt r1, r6
    mov   r1, r1, lsl #1
    ldr   r2, fill_menu
    str   r1, [r2, #{MENU_COUNT:#x}]
    ldr   r2, fill_state
    cmp   r5, #0
    moveq r1, #{GRID_BOTTOM}
    movne r1, #{GRID_TOP}
    strb  r1, [r2, #{STATE_FIRST}]
    pop   {{r4-r6, pc}}
fill_state:
    .word ${{cave_tgt_state}}
fill_menu:
    .word {MENU:#x}
"""

# Replaces the three calls of BUILD_ROWS: builds the rows, then removes the hole cells' buttons
# while the enemy picker is up.
BUILT_ASM = f"""
    push  {{r4-r6, lr}}
    bl    {BUILD_ROWS:#x}
    ldr   r4, built_state
    ldrb  r0, [r4, #{STATE_MODE}]
    cmp   r0, #0
    popeq {{r4-r6, pc}}
    ldr   r5, built_menu
    ldrsh r0, [r5, #{MENU_PAGE:#x}]
    cmp   r0, #{PAGE_LIST}
    popne {{r4-r6, pc}}
    mov   r6, #0
built_loop:
    ldr   r0, [r5, #{MENU_FIRST_SHOWN:#x}]
    add   r0, r0, r6
    ldr   r1, [r5, #{MENU_COUNT:#x}]
    cmp   r0, r1
    bge   built_next
    add   r1, r4, #{STATE_MAP}
    ldrb  r0, [r1, r0]
    cmp   r0, #{HOLE:#x}
    bne   built_next
    ldr   r0, built_buttons
    ldr   r0, [r0]
    add   r1, r6, #{FIRST_ROW_BUTTON}
    mov   r2, #{BUTTON_SIZE}
    mla   r0, r1, r2, r0
    mov   r1, #0
    str   r1, [r0]
built_next:
    add   r6, r6, #1
    cmp   r6, #{LIST_ROWS}
    blt   built_loop
    pop   {{r4-r6, pc}}
built_state:
    .word ${{cave_tgt_state}}
built_menu:
    .word {MENU:#x}
built_buttons:
    .word {BUTTONS_PTR:#x}
"""

# Replaces the BUILD_ROWS call of the PAGE tab's handler, which keeps the cursor's place on the page
# in r5 across the call. On the picker that place can be an empty cell of the new page (one row has
# four enemies, the other fewer), where A did nothing: move it to the same column's other cell.
PAGED_ASM = f"""
    push  {{r4, lr}}
    bl    ${{cave_tgt_built}}
    cmp   r5, #0
    poplt {{r4, pc}}
    ldr   r4, paged_state
    ldrb  r0, [r4, #{STATE_MODE}]
    cmp   r0, #0
    popeq {{r4, pc}}
    ldr   r1, paged_menu
    ldrsh r0, [r1, #{MENU_PAGE:#x}]
    cmp   r0, #{PAGE_LIST}
    popne {{r4, pc}}
    ldr   r2, [r1, #{MENU_FIRST_SHOWN:#x}]
    ldr   r3, [r1, #{MENU_COUNT:#x}]
    add   r0, r2, r5
    cmp   r0, r3
    subge r0, r3, #1
    add   r1, r4, #{STATE_MAP}
    ldrb  r1, [r1, r0]
    cmp   r1, #{HOLE:#x}
    eoreq r0, r0, #1
    sub   r5, r0, r2
    pop   {{r4, pc}}
paged_state:
    .word ${{cave_tgt_state}}
paged_menu:
    .word {MENU:#x}
"""


def _hook(addr: int, old: int, asm: str, note: str) -> AsmPatch:
    return AsmPatch(addr, addr + 4, old, old, asm, note)


PICKER_PATCHES: tuple[CaveCode | AsmPatch | Patch | DataPatch, ...] = (
    *NAME_PATCHES,
    CaveCode("cave_tgt_open", OPEN_ASM, "Fight opens the enemy list"),
    CaveCode("cave_tgt_dispatch", DISPATCH_ASM, "enemy list buttons"),
    _hook(
        FIGHT_JUMP_ENTRY, 0xEA00003A, "b ${cave_tgt_open}", "Fight opens the enemy list"
    ),
    _hook(
        MENU_BUTTON_CALL, 0xEBFFEFEB, "bl ${cave_tgt_dispatch}", "enemy list buttons"
    ),
    CaveCode("cave_tgt_row", ROW_ASM, "one grid row of the enemy list"),
    CaveCode("cave_tgt_fill", FILL_ASM, "fill the enemy list"),
    CaveCode("cave_tgt_built", BUILT_ASM, "remove empty grid cells"),
    CaveCode("cave_tgt_keys", KEYS_ASM, "D-pad on the enemy grid"),
    _hook(MENU_KEYS_CALL, 0xEBFFE917, "bl ${cave_tgt_keys}", "D-pad on the enemy grid"),
    CaveCode("cave_tgt_paged", PAGED_ASM, "PAGE tab keeps the cursor on an enemy"),
    *(
        _hook(
            addr,
            old,
            "bl ${cave_tgt_paged}" if addr == PAGE_TAB_BUILD_CALL else "bl ${cave_tgt_built}",
            "remove empty grid cells",
        )
        for addr, old in BUILD_ROWS_CALLS
    ),
)

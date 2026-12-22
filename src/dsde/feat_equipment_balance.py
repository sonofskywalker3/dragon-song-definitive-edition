"""Equipment balance: attack, defense, and price fixes for gear that is out of line where it is found or sold.

Every such fix goes in this one feature (one installer switch). So far there is one:

Jian's early shoes in the right order: Sneakers and Clogs trade attack and price.

In the original the first town sells Sneakers (attack 30, 100 silver) and the starting purse is 150, so Jian can
wear them before his first fight. The first blue chests and the second town then offer Clogs (attack 15, 40
silver), a step down. Every other weapon that strong in Port Searis costs about 350 and waits for a later visit.

With the two traded, Jian's shoes go up in the order they are met: Sandals 5 (worn at the start), Sneakers 15
(Port Searis, 40 silver), Clogs 30 (the first blue chest, or 100 silver in Perit), Boots 50 (Healriz). The steps
themselves are the original's, so no fight after Perit is harder than it was. Shop lists and chests are untouched.
"""

from dsde.cards_common import ITEM_TABLE
from dsde.patching import Feature, Patch

ITEM_SIZE = 0x14
ITEM_STATS = 0x4  # attack (low half) and defense (high half)
ITEM_PRICE = 0x10
CLOGS = 3
SNEAKERS = 4
CLOGS_ATTACK, CLOGS_PRICE = 15, 40  # the original's
SNEAKERS_ATTACK, SNEAKERS_PRICE = 30, 100


def _swap(
    item: int, name: str, old: tuple[int, int], new: tuple[int, int]
) -> tuple[Patch, ...]:
    entry = ITEM_TABLE + item * ITEM_SIZE
    return (
        Patch(entry + ITEM_STATS, old[0], new[0], f"{name}: attack {new[0]}"),
        Patch(entry + ITEM_PRICE, old[1], new[1], f"{name}: {new[1]} silver"),
    )


_CLOGS = (CLOGS_ATTACK, CLOGS_PRICE)
_SNEAKERS = (SNEAKERS_ATTACK, SNEAKERS_PRICE)
EQUIPMENT_BALANCE = Feature(
    "equipment-balance",
    _swap(SNEAKERS, "Sneakers", _SNEAKERS, _CLOGS)
    + _swap(CLOGS, "Clogs", _CLOGS, _SNEAKERS),
)

"""The steps inside a page of the script editor: every flag that changes a line of dialogue and is not
one of the story events (dsde.script_events) that open a page.

Most record that you talked to someone once, so that they say something else the next time; a few are
puzzle steps or a state the game turns off again (Lucia walking with Jian). A step belongs to the first
page on which it can happen, and is described by what sets it: the kind of thing (talking to someone,
looking at something, a scene, the Y button), the place, and the line shown just before the flag is set.
"""

import struct
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass

from dsde.party_chat import FACE_BASE
from dsde.script_events import STEP_TITLES
from dsde.script_timeline import (
    OP_CLEAR_FLAG,
    PUZZLE_FLAGS,
    PARTY_CHAT_SCRIPT,
    Timeline,
    Ways,
    flag_sets,
    possible,
)

EVENT_TALK, EVENT_DELIVERY = "var0 == 10", "var0 == 77"
QUOTE_LENGTH = 90
PAGE_BREAK = " | "  # dsde.jp_hint_pairs.decode's


@dataclass(frozen=True)
class Step:
    flag: int
    title: str
    quote: str  # the line shown just before the flag is set
    first: int  # the first page it can happen on
    sure: (
        int | None
    )  # the page from which it has certainly happened; None: never certain
    state: bool  # the game turns it off again
    sites: int  # how many places in the scripts set it
    script: int | None = (
        None  # a flag each place uses for itself: the place this step is in
    )


def _triggers(ways: Ways) -> set[str]:
    return {lit[1] for way in ways for lit in way if lit[0] == "var"}


def _quote(text: str) -> tuple[str, str]:
    """(speaker, the first box of a decoded message, without its tags)."""
    first = text.split(PAGE_BREAK)[0].strip()
    speaker = ""
    if first.startswith("<") and ">" in first:
        speaker, first = first[1:].split(">", 1)
    plain = " ".join(first.replace("{", "").replace("}", "").split())
    return speaker.strip(), plain[:QUOTE_LENGTH]


def _title(script: int, ways: Ways, speaker: str, place: str) -> str:
    if script == PARTY_CHAT_SCRIPT:
        return "Press Y and hear this hint"
    triggers = _triggers(ways)
    if EVENT_DELIVERY in triggers and speaker:
        return f"Deliver a package to {speaker} in {place}"
    if EVENT_TALK in triggers:
        if speaker and speaker not in FACE_BASE:
            return f"Talk to {speaker} in {place}"
        return f"Look at or use something in {place}"
    return f"A scene in {place}"


def tested_flags(
    traces: dict[int, dict[int, Ways]], ops: dict[int, list[int]]
) -> set[int]:
    """The flags some way of reaching one of the given ops (the message ops, per script) tests."""
    return {
        flag
        for script, addresses in ops.items()
        for op in addresses
        for way in traces[script].get(op, ())
        for kind, flags in way
        if kind != "var"
        for flag in flags
    }


def steps(
    scripts: list[bytes],
    traces: dict[int, dict[int, Ways]],
    timeline: Timeline,
    flags: set[int],
    text_near: Callable[[int, int], str],
    places: dict[int, str],
) -> list[Step]:
    """A Step for each of the flags that is not a story event and can be set on some page, in page
    order and then in the order of the places.

    text_near(script, address): the decoded text of the message beside the address, or ""."""
    pages = len(timeline.sure)
    events = {event.flag for event in timeline.events}
    sites: dict[int, list[tuple[int, int]]] = defaultdict(list)
    cleared: set[int] = set()
    for script, known in traces.items():
        for flag, addresses in flag_sets(scripts[script], known).items():
            sites[flag] += [(script, pc) for pc in sorted(addresses)]
        for pc in known:
            if struct.unpack_from("<H", scripts[script], pc)[0] == OP_CLEAR_FLAG:
                cleared.add(struct.unpack_from("<h", scripts[script], pc + 2)[0])
    order = list(places)
    out = []
    for flag in flags - events:
        first = next((k for k in range(pages) if flag in timeline.maybe[k]), None)
        if first is None:
            continue
        sure = next((k for k in range(first, pages) if flag in timeline.sure[k]), None)
        where = sites.get(flag, [])
        # from PUZZLE_FLAGS up each place uses the flag for itself: one step per place
        local = (
            sorted({script for script, _ in where}) if flag >= PUZZLE_FLAGS else [None]
        )
        for script in local or [None]:
            mine = [site for site in where if script in (None, site[0])]
            start = (
                first if script is None else max(first, timeline.opens.get(script, 0))
            )
            # describe it by the first place that can set it on its first page
            can = [
                (s, pc)
                for s, pc in mine
                if timeline.opens.get(s, 0) <= start
                and possible(traces[s][pc], timeline.sure[start], timeline.maybe[start])
            ] or mine
            title, quote, rank = (
                "Something the game does by itself",
                "",
                (len(order), 0),
            )
            if can:
                at, pc = can[0]
                speaker, quote = _quote(text_near(at, pc))
                place = places.get(at, f"script {at:03d}")
                title = _title(at, traces[at][pc], speaker, place)
                rank = (order.index(at) if at in order else len(order), pc)
            step = Step(
                flag,
                STEP_TITLES.get(flag, title),
                quote,
                start,
                sure,
                flag in cleared,
                len(mine),
                script,
            )
            out.append(((start, rank), step))
    return [step for _, step in sorted(out, key=lambda pair: pair[0])]

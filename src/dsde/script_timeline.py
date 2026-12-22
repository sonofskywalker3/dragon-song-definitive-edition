"""The story as an ordered list of events, and which lines can play between each two of them.

The game keeps its own ordered list of story points: the Y-button hint tree (script 018) tests one flag per
story point, latest first (dsde.party_chat_hints lists them in that order). Each of those flags is an EVENT
here, and a PAGE is the stretch of play from one event to the next.

For every page two sets of flags are worked out: those certainly set by then, and those that may be set
(side flags: someone talked to, a chest opened, a hint read). A line can play on a page when at least one
way of reaching its code agrees with them, and its place can be reached by then.

Usage (prints each event with where it is set and the lines around it; used to write EVENT_TITLES):
    uv run python -m dsde.script_timeline
"""

import logging
import struct
from collections import defaultdict
from dataclasses import dataclass, field

from dsde.feat_opening import RUN_FLAG, STORY_FLAGS
from dsde.party_chat import Hint
from dsde.party_chat_hints import HINTS
from dsde.script import (
    OP_CALL,
    OP_FLAG_LISTS,
    OP_IF_CMP,
    OP_JUMP,
    OP_RET,
    OP_YES_NO,
    STOP_OPS,
    ScriptError,
    op_length,
)
from dsde.script_events import EVENTS

logger = logging.getLogger(__name__)

OP_SET_FLAG = 0x19
OP_CALL_IF = 0x0E
OP_ALL, OP_ANY, OP_NONE = 0x13, 0x14, 0x15
# ops that hand the interpreter a second piece of code to run (a scene's follow-up, an actor's own
# routine): {op: offset of the u32 code address}. Found as the only operands that point into code
# nothing else reaches; what each does beyond that is not traced.
OP_SIDE_CODE = {0x26: 8, 0x2E: 4, 0x44: 4, 0x4C: 4}
COMPARE_EQUAL = 0
MAX_WAYS = 24  # more ways than this to reach an op: keep only what they all share
PARTY_CHAT_SCRIPT = 18
SAME_SCENE = (
    0x300  # two flags set this close together in one script are set by one scene
)
OP_CLEAR_FLAG = 0x1A
# flags the game sets itself whose moment is known: {flag: the story flag it is set with}
# 0x33: Jian is cursed, in the Coliseum scene that ends with 0x34 (docs/plan-curse.md)
SET_WITH = {0x33: 0x34}
PUZZLE_FLAGS = 0x26A  # from here up: statue, switch, and chest flags, which say nothing about where you can be

Literal = tuple  # ("on" | "off" | "any" | "notall", flags) or ("var", "var0 == 10")
Way = frozenset  # literals that hold along one way of reaching an op
Ways = frozenset  # the ways


def _contradicts(way: Way, literal: Literal) -> bool:
    kind, flags = literal
    if kind == "on":
        return any(k == "off" and set(f) & set(flags) for k, f in way)
    if kind == "off":
        return any(k == "on" and set(f) & set(flags) for k, f in way)
    return False


def _add(ways: Ways, literal: Literal | None) -> Ways:
    if literal is None:
        return ways
    return frozenset(way | {literal} for way in ways if not _contradicts(way, literal))


def _edges(data: bytes, pc: int, ways: Ways) -> list[tuple[int, Ways]]:
    """Where control goes from the op at pc, and the ways that lead there."""
    op = struct.unpack_from("<H", data, pc)[0]
    nxt = pc + op_length(data, pc)
    if op in OP_FLAG_LISTS:
        count, target = struct.unpack_from("<HI", data, pc + 2)
        flags = tuple(sorted(struct.unpack_from(f"<{count}I", data, pc + 8)))
        taken = {OP_ALL: "on", OP_ANY: "any", OP_NONE: "off"}[op]
        passed = {OP_ALL: "notall", OP_ANY: "off", OP_NONE: "any"}[op]
        return [
            (target, _add(ways, (taken, flags))),
            (nxt, _add(ways, (passed, flags))),
        ]
    if op in OP_IF_CMP:
        mode, a, b, target = struct.unpack_from("<HIII", data, pc + 2)
        literal = ("var", f"var{a} == {b}") if mode >> 8 == COMPARE_EQUAL else None
        return [(target, _add(ways, literal)), (nxt, ways)]
    if op == OP_JUMP:
        return [(struct.unpack_from("<I", data, pc + 4)[0], ways)]
    if op == OP_CALL:
        return [(struct.unpack_from("<I", data, pc + 4)[0], ways), (nxt, ways)]
    if op == OP_YES_NO:
        return [(t, ways) for t in struct.unpack_from("<II", data, pc + 4)]
    if op in STOP_OPS or op == OP_RET:
        return []
    if op in OP_SIDE_CODE:
        side = struct.unpack_from("<I", data, pc + OP_SIDE_CODE[op])[0]
        code = struct.unpack_from("<I", data, 4)[0]
        if code <= side < len(data) and side % 4 == 0:
            return [(side, ways), (nxt, ways)]
    return [(nxt, ways)]


def trace(data: bytes) -> dict[int, Ways]:
    """{op address: the ways of reaching it from the script's entry}, for every reachable op.

    An op reached in more than MAX_WAYS ways keeps one way: the literals all of them share."""
    known: dict[int, Ways] = {0: frozenset({frozenset()})}
    merged_down: set[int] = set()
    work = [0]
    while work:
        pc = work.pop()
        try:
            edges = _edges(data, pc, known[pc])
        except (ScriptError, struct.error):
            continue
        for target, ways in edges:
            if not 0 <= target < len(data) - 1 or not ways:
                continue
            new = known.get(target, frozenset()) | ways
            if target in merged_down or len(new) > MAX_WAYS:
                merged_down.add(target)
                new = frozenset({frozenset.intersection(*new)})
            if known.get(target) != new:
                known[target] = new
                work.append(target)
    return known


def shared(ways: Ways) -> Way:
    return frozenset.intersection(*ways) if ways else frozenset()


def flag_sets(data: bytes, known: dict[int, Ways]) -> dict[int, list[int]]:
    """{flag: addresses of the reachable ops that set it}."""
    out: dict[int, list[int]] = defaultdict(list)
    for pc in known:
        if struct.unpack_from("<H", data, pc)[0] == OP_SET_FLAG:
            out[struct.unpack_from("<h", data, pc + 2)[0]].append(pc)
    return out


@dataclass(frozen=True)
class Event:
    flag: int  # the flag the hint tree tests for this story point
    group: tuple[int, ...]  # an "any of these" story point: its flags
    hint: str  # what the party says on Y once it has happened
    title: str
    read: bool  # the title was read from the scene, not inferred from the hint


@dataclass
class Timeline:
    events: list[
        Event
    ]  # page k runs from events[k - 1] (page 0: the start) to events[k]
    sure: list[set[int]]  # per page: flags certainly set
    maybe: list[set[int]]  # per page: flags that may be set
    opens: dict[int, int] = field(
        default_factory=dict
    )  # script -> the first page its place can be reached on


def story_events(set_by_chat: set[int]) -> list[Event]:
    """dsde.script_events.EVENTS with each event's hint and flag group from the hint tree.

    Warns when the two disagree: a story point of the hint tree that EVENTS leaves out (other than the
    flags the Retold opening sets before the player has control, and the flags script 018 sets itself,
    which only record that a hint was read), or an EVENTS flag the hint tree does not test."""
    tree: dict[int, Hint] = {}
    for hint in reversed(HINTS):
        if isinstance(hint, Hint):
            path = hint.when.on + hint.when.any_on
            if path:
                tree.setdefault(path[-1], hint)
    listed = {flag for flag, _, _ in EVENTS}
    for flag in tree.keys() - listed - set(STORY_FLAGS) - set_by_chat:
        logger.warning("hint tree story point %#x is not in script_events.EVENTS", flag)
    events = []
    for flag, title, read in EVENTS:
        hint = tree.get(flag)
        if hint is None:
            logger.warning(
                "script_events.EVENTS flag %#x is not a hint tree story point", flag
            )
        events.append(
            Event(
                flag,
                hint.when.any_on if hint else (),
                hint.said if hint else "",
                title,
                read,
            )
        )
    return events


def possible(ways: Ways, sure: set[int], maybe: set[int]) -> bool:
    """Whether at least one way agrees with the flags certainly set and those that may be."""
    can = sure | maybe
    for way in ways:
        for kind, flags in way:
            if kind == "on" and not set(flags) <= can:
                break
            if kind == "off" and set(flags) & sure:
                break
            if kind == "any" and not set(flags) & can:
                break
            if kind == "notall" and set(flags) <= sure:
                break
        else:
            return True
    return False


def _opens(place_from: dict[int, int], order: list[int]) -> dict[int, int]:
    """{script: the first page its place can be reached on}, for the scripts of order (the places in
    story order). A place with no story event of its own opens with the place before it; one whose
    first event is set by the game opens no later than the next place."""
    out: dict[int, int] = {}
    before = 0
    for i, script in enumerate(order):
        own = place_from.get(script)
        later = [place_from[s] for s in order[i + 1 :] if s in place_from]
        if own is None:
            own = before
        elif later and own > later[0]:
            own = later[0]
        out[script] = before = own
    return out


def build(
    scripts: list[bytes], traces: dict[int, dict[int, Ways]], order: list[int]
) -> Timeline:
    """order: the scripts of the places, in story order."""
    sites: dict[int, list[tuple[int, int]]] = defaultdict(
        list
    )  # flag -> (script, op address)
    for script, known in traces.items():
        for flag, ops in flag_sets(scripts[script], known).items():
            sites[flag] += [(script, pc) for pc in ops]
    set_by_chat = {
        f for f, where in sites.items() if all(s == PARTY_CHAT_SCRIPT for s, _ in where)
    }
    events = story_events(set_by_chat)
    pages = len(events) + 1
    page_of = {
        event.flag: k + 1 for k, event in enumerate(events)
    }  # the page an event opens
    # a place can be reached on the page before the first event set there
    place_from: dict[int, int] = {}
    for event in events:
        if event.flag >= PUZZLE_FLAGS:
            continue
        for script, _ in sites.get(event.flag, []):
            place_from[script] = min(
                place_from.get(script, pages), page_of[event.flag] - 1
            )
    opens = _opens(place_from, order)
    # the Retold opening sets its flags before the player has control: they hold from the first page
    sure = [set(STORY_FLAGS) for _ in range(pages)]
    maybe: list[set[int]] = [set() for _ in range(pages)]
    for k, event in enumerate(events):
        for page in range(k + 1, pages):
            if (
                event.group
            ):  # one of the group is enough for the story point; all by the next one
                (sure if page > k + 1 else maybe)[page].update(event.group)
            else:
                sure[page].add(event.flag)
    # a flag set by the same scene as an event's flag is certain with it
    for flag, where in sites.items():
        if flag in page_of:
            continue
        for script, pc in where:
            for event in events:
                near = [
                    p
                    for s, p in sites.get(event.flag, [])
                    if s == script and abs(p - pc) < SAME_SCENE
                ]
                if near and traces[script][near[0]] == traces[script][pc]:
                    for page in range(page_of[event.flag], pages):
                        sure[page].add(flag)
    # a flag no script sets is set by the game itself (a boss beaten, an area entered): taken as certain
    # from the page of the nearest lower-numbered flag whose page is known
    tested = {
        f
        for known in traces.values()
        for ways in known.values()
        for way in ways
        for kind, flags in way
        if kind != "var"
        for f in flags
    }
    first_sure = {
        f: next(k for k in range(pages) if f in sure[k]) for f in set().union(*sure)
    }
    for flag, partner in SET_WITH.items():
        first_sure[flag] = first_sure[partner]
        for page in range(first_sure[partner], pages):
            sure[page].add(flag)
        if first_sure[partner]:  # set during the scene that ends the page before
            maybe[first_sure[partner] - 1].add(flag)
    for flag in sorted(tested - sites.keys() - first_sure.keys()):
        lower = [f for f in first_sure if f < flag]
        start = first_sure[max(lower)] if lower else 0
        first_sure[flag] = start
        for page in range(start, pages):
            sure[page].add(flag)
    # every other flag may be set from the first page on which one of its set sites can run
    changed = True
    while changed:
        changed = False
        for flag, where in sites.items():
            if flag in first_sure:  # a story flag is never set before its own page
                continue
            if flag == RUN_FLAG:  # set and cleared again before the player has control
                continue
            for page in range(pages):
                if flag in sure[page] or flag in maybe[page]:
                    continue
                if any(
                    opens.get(s, 0) <= page
                    and possible(traces[s][pc], sure[page], maybe[page])
                    for s, pc in where
                ):
                    for later in range(page, pages):
                        if flag not in sure[later]:
                            maybe[later].add(flag)
                    changed = True
                    break
    # a flag some script clears (a member in the party, a job in hand) is never certain
    story = {e.flag for e in events}
    for script, known in traces.items():
        for pc in known:
            if struct.unpack_from("<H", scripts[script], pc)[0] != OP_CLEAR_FLAG:
                continue
            flag = struct.unpack_from("<h", scripts[script], pc + 2)[0]
            if flag in story:
                continue
            for page in range(pages):
                if flag in sure[page]:
                    sure[page].discard(flag)
                    maybe[page].add(flag)
    return Timeline(events, sure, maybe, opens)

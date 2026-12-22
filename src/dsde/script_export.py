"""Every line of dialogue in the game, with the story flags that gate it, as data for the script editor.

For each message op of each event script (script.dat): the place, the speaker, the text of the original
game, the text the Retold build shows now (where it differs), the Japanese line, and the condition under
which the line plays. The condition comes from a data-flow pass over the script's code: a literal such as
"flag 0x29 is set" holds at an op when it holds on every path from the script's entry to that op.

The editor (dsde.script_editor) groups lines by "stage": the highest story flag a line needs set. Flags
were handed out in story order, chapter by chapter, so the stage list reads as the story does.

Usage:
    uv run python -m dsde.script_export [--retold build/.../files/script.dat] [--out build/script_editor/script.json]
"""

import argparse
import json
import logging
import struct
from collections import defaultdict
from pathlib import Path

from dsde.archive import decompress, read_archive
from dsde.edition_check import changes
from dsde.feat_text import TEXT_CODES, VANILLA_SCRIPTS
from dsde.jp_hint_pairs import USA_LINE_WIDTH, USA_TABLE, decode
from dsde.jp_text import TABLE as JP_TABLE
from dsde.party_chat import FACE_BASE, PAGE_LINES, Hint
from dsde.party_chat_hints import HINTS
from dsde.party_chat_places import Place
from dsde import party_chat_places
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
from dsde.text_dump import EXTRA_PUNCT, JP_DIR, message_ops

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RETOLD = (
    ROOT / "build" / "script_editor" / "retold_extract" / "files" / "script.dat"
)
DEFAULT_OUT = ROOT / "build" / "script_editor" / "script.json"
OP_SET_FLAG = 0x19
OP_CALL_IF = 0x0E
OP_ALL, OP_ANY, OP_NONE = 0x13, 0x14, 0x15
# ops that hand the interpreter a second piece of code to run (a scene's follow-up, an actor's own
# routine): {op: offset of the u32 code address}. Found as the only operands that point into code
# nothing else reaches; what each does beyond that is not traced.
OP_SIDE_CODE = {0x26: 8, 0x2E: 4, 0x44: 4, 0x4C: 4}
KIND_SCENE, KIND_TALK, KIND_DELIVERY = (
    "Story scenes",
    "Talking to people",
    "Gad's Express deliveries",
)
EVENT_TALK, EVENT_DELIVERY, EVENT_MAP = "var0 == 10", "var0 == 77", "var0 == 1"
ENDING_MAP = "var1 == 258"
ENDING = "Ending"
PARTY_CHAT_SCRIPT = 18
PAGE_MARK = " | "  # dsde.jp_hint_pairs.decode's page break
EDITOR_PAGE = "\n---\n"  # the editor's: a line of three dashes
COMPARES = {0: "==", 1: "!=", 2: ">", 3: ">=", 4: "<", 5: "<="}
SNIPPET = 70
MAX_NAME = 20
# script -> place, in the order the story reaches them (docs/story-npcs.md section 0)
PLACES = {
    26: "Opening narration",
    1: "Port Searis",
    2: "Thieves' Woods",
    3: "Perit Village",
    13: "Delrich Temple",
    4: "Healriz",
    5: "San Coliseum side of Healriz",
    14: "Roland Forest",
    7: "Port Olbeage",
    15: "Cathedral of Althena",
    8: "Leephon City",
    9: "Zethos Castle",
    16: "Sungrid Bridge",
    10: "Underground Tunnel and Lind Village",
    19: "Sandra Desert",
    20: "Elda Canyon",
    6: "White Dragon Cave",
    17: "Red Dragon Cave",
    22: "Black Dragon Cave",
    23: "Blue Dragon Cave",
    11: "Noapeace",
    12: "Rebric Village",
    25: "Tower of Kirlis",
    24: "Negri Ocean Lab",
    21: "Vile Castle and the endgame",
    PARTY_CHAT_SCRIPT: "Party chat (Y button)",
    27: ENDING,  # no script 027 has text: the ending's lines are script 026's, on map 258
}
STORY_ORDER = {script: i for i, script in enumerate(PLACES)}

Literal = tuple  # ("on" | "off" | "any" | "notall", flags) or ("var" | "notvar", text)


def _edges(data: bytes, pc: int, state: frozenset) -> list[tuple[int, frozenset]]:
    """Where control goes from the op at pc, and what is known on each way."""
    op = struct.unpack_from("<H", data, pc)[0]
    nxt = pc + op_length(data, pc)
    if op in OP_FLAG_LISTS:
        count, target = struct.unpack_from("<HI", data, pc + 2)
        flags = tuple(sorted(struct.unpack_from(f"<{count}I", data, pc + 8)))
        taken = {OP_ALL: "on", OP_ANY: "any", OP_NONE: "off"}[op]
        passed = {OP_ALL: "notall", OP_ANY: "off", OP_NONE: "any"}[op]
        return [(target, state | {(taken, flags)}), (nxt, state | {(passed, flags)})]
    if op in OP_IF_CMP:
        mode, a, b, target = struct.unpack_from("<HIII", data, pc + 2)
        text = f"var{a} {COMPARES.get(mode >> 8, f'cmp{mode >> 8}')} {b}"
        if op == OP_CALL_IF:
            return [(target, state | {("var", text)}), (nxt, state)]
        return [(target, state | {("var", text)}), (nxt, state | {("notvar", text)})]
    if op == OP_JUMP:
        return [(struct.unpack_from("<I", data, pc + 4)[0], state)]
    if op == OP_CALL:
        return [(struct.unpack_from("<I", data, pc + 4)[0], state), (nxt, state)]
    if op == OP_YES_NO:
        return [(t, state) for t in struct.unpack_from("<II", data, pc + 4)]
    if op in STOP_OPS or op == OP_RET:
        return []
    if op in OP_SIDE_CODE:
        side = struct.unpack_from("<I", data, pc + OP_SIDE_CODE[op])[0]
        code = struct.unpack_from("<I", data, 4)[0]
        if code <= side < len(data) and side % 4 == 0:
            return [(side, state), (nxt, state)]
    return [(nxt, state)]


def conditions(data: bytes) -> dict[int, frozenset]:
    """{op address: literals that hold on every path from the entry to it}, for every reachable op."""
    known: dict[int, frozenset] = {0: frozenset()}
    work = [0]
    while work:
        pc = work.pop()
        try:
            edges = _edges(data, pc, known[pc])
        except (ScriptError, struct.error):
            continue
        for target, state in edges:
            if not 0 <= target < len(data) - 1:
                continue
            merged = state if target not in known else known[target] & state
            if known.get(target) != merged:
                known[target] = merged
                work.append(target)
    return known


def flag_sets(data: bytes, known: dict[int, frozenset]) -> dict[int, list[int]]:
    """{flag: addresses of the reachable ops that set it}."""
    out: dict[int, list[int]] = defaultdict(list)
    for pc in known:
        if struct.unpack_from("<H", data, pc)[0] == OP_SET_FLAG:
            out[struct.unpack_from("<h", data, pc + 2)[0]].append(pc)
    return out


def editor_text(raw: str) -> str:
    """decode()'s text in the editor's form: one game line per line, '---' between text boxes."""
    text = raw.removesuffix(PAGE_MARK).replace(PAGE_MARK, EDITOR_PAGE)
    return "\n".join(line.rstrip() for line in text.split("\n"))


def speaker_of(text: str) -> str:
    """The name in the opening speaker tag. The Retold opening also uses the tag's color for Jian's
    asides, whole sentences, which are not names."""
    if text.startswith("<") and ">" in text:
        name = text[1 : text.index(">")]
        if len(name) <= MAX_NAME and not set(name) & set(".,!?"):
            return name
    return ""


def summarize(literals: frozenset) -> dict:
    """The flag part of a condition, sorted into what the editor shows."""
    on: set[int] = set()
    off: set[int] = set()
    either: list[list[int]] = []
    not_all: list[list[int]] = []
    trigger = sorted(lit[1] for lit in literals if lit[0] == "var")
    for kind, flags in (lit for lit in literals if lit[0] not in ("var", "notvar")):
        if kind == "on" or (kind == "any" and len(flags) == 1):
            on.update(flags)
        elif kind == "off" or (kind == "notall" and len(flags) == 1):
            off.update(flags)
        elif kind == "any":
            either.append(list(flags))
        else:
            not_all.append(list(flags))
    kind = KIND_SCENE
    if EVENT_TALK in trigger:
        kind = KIND_TALK
    elif EVENT_DELIVERY in trigger:
        kind = KIND_DELIVERY
    return {
        "kind": kind,
        "on": sorted(on),
        "off": sorted(off),
        "any": sorted(either),
        "notall": sorted(not_all),
        "trigger": trigger,
    }


def chat_stages() -> list[tuple[int, int]]:
    """(code address of a Y-button hint, the flag that picks it), sorted by address.

    The hint tree tests chapter flags first and the hint's own flag last, so the flag that says when a
    hint plays is the last one on its path, not the highest-numbered. dsde.party_chat_hints lists each
    hint's flags in path order. A hint reached at several story points counts at the earliest."""
    stages: dict[int, int] = {}
    for hint in HINTS:  # latest story point first, so the earliest one is written last
        if isinstance(hint, Hint):
            path = hint.when.on + hint.when.any_on
            stages[hint.leaf] = path[-1] if path else 0
    return sorted(stages.items())


def _scripts(dat: bytes) -> list[bytes]:
    return [decompress(raw) for raw in read_archive(dat)]


def export(retold_dat: Path) -> dict:
    table = USA_TABLE | EXTRA_PUNCT
    vanilla = _scripts(VANILLA_SCRIPTS.read_bytes())
    now = {
        (c.script, c.op): c.new
        for c in changes(VANILLA_SCRIPTS.read_bytes(), retold_dat.read_bytes())
    }
    retold = _scripts(retold_dat.read_bytes())
    hint_stages = chat_stages()
    lines = []
    set_at: dict[int, list[tuple[int, int]]] = defaultdict(list)
    tested: dict[int, int] = defaultdict(int)
    for script, data in enumerate(vanilla):
        ops = message_ops(data)
        if not ops:
            continue
        known = conditions(data)
        # a line the original reaches and the Retold build's code no longer does (a replaced scene)
        still = known if retold[script] == data else conditions(retold[script])
        for flag, sites in flag_sets(data, known).items():
            set_at[flag] += [(script, pc) for pc in sites]
        jp_path = JP_DIR / f"{script:03d}.bin"
        jp = jp_path.read_bytes() if jp_path.exists() else b""
        jp_ops = message_ops(jp)
        for index, message in enumerate(ops):
            original = editor_text(decode(data, message.text, table, USA_LINE_WIDTH))
            changed = now.get((script, message.op))
            current = (
                editor_text(decode(changed, 0, table, USA_LINE_WIDTH))
                if changed
                else original
            )
            cond = summarize(known.get(message.op, frozenset()))
            if script == PARTY_CHAT_SCRIPT:
                before = [flag for leaf, flag in hint_stages if leaf <= message.op]
                if before:
                    cond["stage"] = before[-1]
            for flag in (
                cond["on"] + cond["off"] + sum(cond["any"] + cond["notall"], [])
            ):
                tested[flag] += 1
            lines.append(
                {
                    "key": f"{script:03d}@{message.op:#06x}",
                    "script": script,
                    "index": index,
                    "place": PLACES.get(script, f"Script {script:03d}"),
                    "speaker": speaker_of(current),
                    "text": current,
                    "original": original if original != current else "",
                    "japanese": editor_text(decode(jp, jp_ops[index].text, JP_TABLE))
                    if index < len(jp_ops)
                    else "",
                    "traced": message.op in known,
                    "removed": ((script, message.op) in now and changed is None)
                    or (message.op in known and message.op not in still),
                    **cond,
                }
            )
    for (script, op), text in now.items():  # message ops the Retold build adds
        if op >= len(vanilla[script]) and text is not None:
            current = editor_text(decode(text, 0, table, USA_LINE_WIDTH))
            lines.append(
                {
                    "key": f"{script:03d}@{op:#06x}",
                    "script": script,
                    "index": -1,
                    "place": PLACES.get(script, f"Script {script:03d}"),
                    "speaker": speaker_of(current),
                    "text": current,
                    "original": "",
                    "japanese": "",
                    "traced": False,
                    "removed": False,
                    "added": True,
                    **summarize(frozenset()),
                }
            )
    kinds = (KIND_SCENE, KIND_TALK, KIND_DELIVERY)
    for line in lines:
        if ENDING_MAP in line["trigger"]:
            line["place"] = ENDING
    places = list(dict.fromkeys(PLACES.values()))
    lines.sort(
        key=lambda m: (
            places.index(m["place"]) if m["place"] in places else len(places),
            kinds.index(m["kind"]),
            not m.get(
                "added", False
            ),  # a scene the Retold build adds plays before the old ones
            m["key"],
        )
    )
    flags = _flag_rows(lines, set_at, tested)
    return {
        "lines": lines,
        "flags": flags,
        "places": places,
        "kinds": list(kinds),
        "chat_places": ["Anywhere"]
        + [p.name for p in vars(party_chat_places).values() if isinstance(p, Place)],
        "party": list(FACE_BASE),
        "line_width": USA_LINE_WIDTH,
        "page_lines": PAGE_LINES,
        "letters": "".join(sorted(c for c in TEXT_CODES if len(c) == 1 and c != "\n"))
        + '[]-"',
    }


def _flag_rows(lines: list[dict], set_at: dict, tested: dict) -> list[dict]:
    """The tested flags by number (the game numbers them chapter by chapter), each with the place that
    sets it and the line said just before. A flag no script sets is set by the game itself, after a
    battle for one."""
    rows = []
    for flag in sorted(tested):
        sites = sorted(
            set_at.get(flag, []), key=lambda s: (STORY_ORDER.get(s[0], 99), s[1])
        )
        where, after = "", ""
        if sites:
            script, pc = sites[0]
            where = PLACES.get(script, f"Script {script:03d}")
            before = [
                m
                for m in lines
                if m["script"] == script
                and m["index"] >= 0
                and int(m["key"][4:], 16) < pc
            ]
            if before:
                last = max(before, key=lambda m: int(m["key"][4:], 16))
                after = " ".join(last["text"].replace("---", " ").split())[:SNIPPET]
        rows.append(
            {"flag": flag, "where": where, "after": after, "tests": tested[flag]}
        )
    return rows


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(prog="dsde.script_export")
    parser.add_argument("--retold", type=Path, default=DEFAULT_RETOLD)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    data = export(args.retold)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    logger.info(
        "wrote %d lines, %d flags to %s",
        len(data["lines"]),
        len(data["flags"]),
        args.out,
    )


if __name__ == "__main__":
    main()

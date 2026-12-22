"""Every line of dialogue in the game, with the stretch of the story in which it can play, as data for the
script editor (dsde.script_editor).

For each message op of each event script (script.dat, as the Retold build has it): the place, the speaker,
the text shown now, the original game's text where Retold changed it, the Japanese line with its literal
English translation (script_editor/japanese_literal.json), and the PAGES it
can play on. A page is the play between two story events (dsde.script_timeline, dsde.script_events): a
line is on a page when its code can be reached with the flags of that stretch and its place can be reached
by then.

Usage:
    uv run python -m dsde.script_export [--retold build/.../files/script.dat] [--out build/script_editor/script.json]
"""

import argparse
import json
import logging
from pathlib import Path

from dsde import party_chat_places
from dsde.archive import decompress, read_archive
from dsde.edition_check import changes
from dsde.feat_text import TEXT_CODES, VANILLA_SCRIPTS
from dsde.jp_hint_pairs import USA_LINE_WIDTH, USA_TABLE, decode
from dsde.jp_text import TABLE as JP_TABLE
from dsde.party_chat import FACE_BASE, PAGE_LINES
from dsde.party_chat_places import Place
from dsde.feat_opening import RUN_FLAG, STORY_FLAGS
from dsde.script_events import START_TITLE
from dsde.script_steps import steps, tested_flags
from dsde.script_timeline import (
    PARTY_CHAT_SCRIPT,
    Timeline,
    Ways,
    build,
    possible,
    shared,
    trace,
)
from dsde.text_dump import EXTRA_PUNCT, JP_DIR, message_ops

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RETOLD = (
    ROOT / "build" / "script_editor" / "retold_extract" / "files" / "script.dat"
)
DEFAULT_OUT = ROOT / "build" / "script_editor" / "script.json"
# {line key: the Japanese line translated literally into English}, shown beside each line
LITERAL = ROOT / "script_editor" / "japanese_literal.json"
KIND_SCENE, KIND_TALK, KIND_DELIVERY = (
    "Story scenes",
    "Talking to people",
    "Gad's Express deliveries",
)
KINDS = (KIND_SCENE, KIND_TALK, KIND_DELIVERY)
EVENT_TALK, EVENT_DELIVERY = "var0 == 10", "var0 == 77"
OPENING_SCRIPT = 26
ENDING_MAP = "var1 == 258"
ENDING = "Ending"
PAGE_MARK = " | "  # dsde.jp_hint_pairs.decode's page break
EDITOR_PAGE = "\n---\n"  # the editor's: a line of three dashes
MAX_NAME = 20
SAME_HANDLER = 0x40  # a flag is set within this many bytes of the line it goes with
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


def summarize(ways: Ways) -> dict:
    """What every way of reaching a line has in common, sorted into what the editor shows."""
    literals = shared(ways)
    on: set[int] = set()
    off: set[int] = set()
    one_of: list[list[int]] = []
    not_all: list[list[int]] = []
    triggers = {lit[1] for way in ways for lit in way if lit[0] == "var"}
    for kind, flags in (lit for lit in literals if lit[0] != "var"):
        if kind == "on" or (kind == "any" and len(flags) == 1):
            on.update(flags)
        elif kind == "off" or (kind == "notall" and len(flags) == 1):
            off.update(flags)
        elif kind == "any":
            one_of.append(list(flags))
        else:
            not_all.append(list(flags))
    kind = KIND_SCENE
    if EVENT_TALK in triggers:
        kind = KIND_TALK
    elif EVENT_DELIVERY in triggers:
        kind = KIND_DELIVERY
    return {
        "kind": kind,
        "on": sorted(on),
        "off": sorted(off),
        "any": sorted(one_of),
        "notall": sorted(not_all),
        "ending": ENDING_MAP in triggers,
    }


def _scripts(dat: bytes) -> list[bytes]:
    return [decompress(raw) for raw in read_archive(dat)]


def _ranges(pages: list[int]) -> list[list[int]]:
    out: list[list[int]] = []
    for page in pages:
        if out and out[-1][1] == page - 1:
            out[-1][1] = page
        else:
            out.append([page, page])
    return out


def line_pages(script: int, cond: dict, ways: Ways, timeline: Timeline) -> list[int]:
    """The pages a line's flags allow, wherever its place is."""
    last = len(timeline.sure) - 1
    if script == OPENING_SCRIPT:
        return [last] if cond["ending"] else [0]
    return [
        page
        for page in range(last + 1)
        if possible(ways, timeline.sure[page], timeline.maybe[page])
    ]


def gate(lines: list[dict], opens: dict[int, int]) -> None:
    """Drop the pages on which a line's place cannot be reached yet. A scene whose flags only allow
    pages before its place opens shows the place opens sooner (its first event is one the game sets
    itself): the place then opens on the last page that scene allows."""
    for line in lines:
        script = line["script"]
        if script in opens and line["pages"] and line["kind"] == KIND_SCENE:
            opens[script] = min(opens[script], line["pages"][-1])
    for line in lines:
        first = opens.get(line["script"], 0)
        line["pages"] = _ranges([page for page in line["pages"] if page >= first])


def export(retold_dat: Path) -> dict:
    table = USA_TABLE | EXTRA_PUNCT
    vanilla = _scripts(VANILLA_SCRIPTS.read_bytes())
    retold = _scripts(retold_dat.read_bytes())
    now = {
        (c.script, c.op): c.new
        for c in changes(VANILLA_SCRIPTS.read_bytes(), retold_dat.read_bytes())
    }
    traces = {n: trace(data) for n, data in enumerate(retold) if len(data) > 8}
    order = [s for s in PLACES if s not in (OPENING_SCRIPT, PARTY_CHAT_SCRIPT)]
    timeline = build(retold, traces, order)
    opens = dict(timeline.opens)
    literal = (
        json.loads(LITERAL.read_text(encoding="utf-8")) if LITERAL.exists() else {}
    )
    lines = []
    for script, data in enumerate(vanilla):
        ops = message_ops(data)
        if not ops:
            continue
        known = traces[script]
        was_reached = trace(data) if retold[script] != data else known
        jp_path = JP_DIR / f"{script:03d}.bin"
        jp = jp_path.read_bytes() if jp_path.exists() else b""
        jp_ops = message_ops(jp)
        texts = [
            (i, m.op, decode(data, m.text, table, USA_LINE_WIDTH))
            for i, m in enumerate(ops)
        ]
        texts += [
            (-1, op, None)
            for (s, op), text in now.items()
            if s == script and op >= len(data) and text is not None
        ]
        ways: Ways = frozenset({frozenset()})
        for index, op, raw in sorted(texts, key=lambda t: t[1]):
            original = editor_text(raw) if raw is not None else ""
            changed = now.get((script, op))
            current = (
                editor_text(decode(changed, 0, table, USA_LINE_WIDTH))
                if changed
                else original
            )
            traced = op in known
            if traced:  # a line the trace does not reach is taken to belong to the scene before it
                ways = known[op]
            cond = summarize(ways)
            removed = ((script, op) in now and changed is None) or (
                op in was_reached and not traced
            )
            lines.append(
                {
                    "key": f"{script:03d}@{op:#06x}",
                    "script": script,
                    "index": index,
                    "place": ENDING
                    if cond["ending"]
                    else PLACES.get(script, f"Script {script:03d}"),
                    "speaker": speaker_of(current),
                    "text": current,
                    "original": original if original != current else "",
                    "japanese": editor_text(decode(jp, jp_ops[index].text, JP_TABLE))
                    if 0 <= index < len(jp_ops)
                    else "",
                    "literal": literal.get(f"{script:03d}@{op:#06x}", ""),
                    "traced": traced,
                    "removed": removed,
                    "added": index < 0,
                    "kind": cond["kind"],
                    "on": cond["on"],
                    "off": cond["off"],
                    "any": cond["any"],
                    "notall": cond["notall"],
                    "_ways": ways,
                    "pages": []
                    if removed
                    else line_pages(script, cond, ways, timeline),
                }
            )
    gate(lines, opens)
    # the Retold wake-up scene plays before its flags are set: it belongs on the first page. A line of
    # the original game that those flags rule out for good is one the Retold build no longer plays.
    before = set(STORY_FLAGS) | {RUN_FLAG}
    for line in lines:
        ways = line.pop("_ways")
        if line["pages"] or line["removed"] or not possible(ways, set(), before):
            continue
        if line["added"]:
            line["pages"] = [[0, 0]]
        else:
            line["removed"] = True
    table = USA_TABLE | EXTRA_PUNCT
    spoken = {n: message_ops(data) for n, data in enumerate(retold)}

    def text_near(script: int, address: int) -> str:
        """The message just before the address, or else just after it: the line a flag is set with."""
        before = [m for m in spoken[script] if 0 <= address - m.op <= SAME_HANDLER]
        after = [m for m in spoken[script] if 0 < m.op - address <= SAME_HANDLER]
        near = before[-1:] or after[:1]
        if not near:
            return ""
        return decode(retold[script], near[0].text, table, USA_LINE_WIDTH)

    tested = tested_flags(
        traces, {n: [m.op for m in ops] for n, ops in spoken.items() if n in traces}
    )
    inside = steps(retold, traces, timeline, tested, text_near, PLACES)
    places = list(dict.fromkeys(PLACES.values()))
    lines.sort(
        key=lambda m: (
            places.index(m["place"]) if m["place"] in places else len(places),
            KINDS.index(m["kind"]),
            not m["added"],  # a scene the Retold build adds plays before the old ones
            m["key"],
        )
    )
    pages = [{"flag": 0, "title": START_TITLE, "read": True, "hint": ""}] + [
        {"flag": e.flag, "title": e.title, "read": e.read, "hint": e.hint}
        for e in timeline.events
    ]
    for script, first in opens.items():
        pages[first].setdefault("opens", []).append(PLACES[script])
    return {
        "lines": lines,
        "pages": pages,
        "steps": [
            {
                "flag": step.flag,
                "title": step.title,
                "quote": step.quote,
                "first": step.first,
                "sure": step.sure,
                "state": step.state,
                "sites": step.sites,
                "script": step.script,
            }
            for step in inside
        ],
        "places": places,
        "kinds": list(KINDS),
        "chat_places": ["Anywhere"]
        + [p.name for p in vars(party_chat_places).values() if isinstance(p, Place)],
        "party": list(FACE_BASE),
        "line_width": USA_LINE_WIDTH,
        "page_lines": PAGE_LINES,
        "letters": "".join(sorted(c for c in TEXT_CODES if len(c) == 1 and c != "\n"))
        + '[]-"',
    }


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(prog="dsde.script_export")
    parser.add_argument("--retold", type=Path, default=DEFAULT_RETOLD)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    data = export(args.retold)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    nowhere = sum(1 for m in data["lines"] if not m["pages"] and not m["removed"])
    logger.info(
        "wrote %d lines on %d pages to %s (%d lines fit no page)",
        len(data["lines"]),
        len(data["pages"]),
        args.out,
        nowhere,
    )


if __name__ == "__main__":
    main()

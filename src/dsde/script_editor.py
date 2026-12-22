"""The script editor: a local page listing every line of dialogue by story stage, each in an editable box.

Serves script_editor/editor.html with the data from dsde.script_export, and saves what is typed to
script_editor/edits.json (each edited line with the text it replaces and a note, plus new party chats).
Nothing is built from the edits here: they are applied to the Retold edition in a separate step.

Usage:
    uv run python -m dsde.script_editor              # this computer only, opens the browser
    uv run python -m dsde.script_editor --lan        # also reachable from other devices on the network
    uv run python -m dsde.script_editor --refresh    # rebuild the line data first (after a new Retold build)
"""

import argparse
import json
import logging
import os
import webbrowser
from datetime import UTC, datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from dsde.script_export import DEFAULT_OUT, DEFAULT_RETOLD, ROOT, export

logger = logging.getLogger(__name__)

PAGE = ROOT / "script_editor" / "editor.html"
EDITS = ROOT / "script_editor" / "edits.json"
PORT = 8765
LOCAL = "127.0.0.1"
EVERYWHERE = "0.0.0.0"
MAX_BODY = 8_000_000
JSON_TYPE = "application/json; charset=utf-8"
HTML_TYPE = "text/html; charset=utf-8"
EMPTY_EDITS = {"version": 1, "lines": {}, "chats": []}


def load_edits() -> dict:
    if not EDITS.exists():
        return dict(EMPTY_EDITS)
    return json.loads(EDITS.read_text(encoding="utf-8"))


def save_edits(edits: dict) -> None:
    """Write the edits file whole, through a temporary file, so a crash cannot leave half of it."""
    edits["saved"] = datetime.now(UTC).isoformat(timespec="seconds")
    temp = EDITS.with_suffix(".tmp")
    temp.write_text(json.dumps(edits, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(temp, EDITS)


class Handler(BaseHTTPRequestHandler):
    def _send(self, body: bytes, kind: str, status: HTTPStatus = HTTPStatus.OK) -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/":
            self._send(PAGE.read_bytes(), HTML_TYPE)
        elif self.path == "/data":
            self._send(DEFAULT_OUT.read_bytes(), JSON_TYPE)
        elif self.path == "/edits":
            self._send(json.dumps(load_edits(), ensure_ascii=False).encode(), JSON_TYPE)
        else:
            self._send(b"not found", HTML_TYPE, HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        if self.path != "/save" or not 0 < length <= MAX_BODY:
            self._send(b"bad request", HTML_TYPE, HTTPStatus.BAD_REQUEST)
            return
        try:
            edits = json.loads(self.rfile.read(length))
            lines, chats = edits["lines"], edits["chats"]
        except (ValueError, KeyError, TypeError):
            logger.warning("rejected a save that was not an edits document")
            self._send(b"bad request", HTML_TYPE, HTTPStatus.BAD_REQUEST)
            return
        save_edits({"version": 1, "lines": lines, "chats": chats})
        self._send(
            json.dumps({"ok": True, "lines": len(lines), "chats": len(chats)}).encode(),
            JSON_TYPE,
        )

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002 (the base class's name)
        logger.debug(format, *args)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(prog="dsde.script_editor")
    parser.add_argument(
        "--lan", action="store_true", help="let other devices on the network open it"
    )
    parser.add_argument(
        "--refresh", action="store_true", help="rebuild the line data first"
    )
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if args.refresh or not DEFAULT_OUT.exists():
        DEFAULT_OUT.parent.mkdir(parents=True, exist_ok=True)
        DEFAULT_OUT.write_text(
            json.dumps(export(DEFAULT_RETOLD), ensure_ascii=False), encoding="utf-8"
        )
    server = ThreadingHTTPServer(
        (EVERYWHERE if args.lan else LOCAL, args.port), Handler
    )
    url = f"http://localhost:{args.port}/"
    logger.info("script editor at %s (edits go to %s); Ctrl+C stops it", url, EDITS)
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logger.info("stopped")


if __name__ == "__main__":
    main()

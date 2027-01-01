# /// script
# dependencies = ["markdown-it-py"]
# ///
"""Edit the posts in the browser, on this computer only: uv run edit.py, then open http://127.0.0.1:8741/
It serves its own copy of the site from a temporary folder. It shows drafts/*.md too, which are never published.
A save changes the post's file and builds docs/ again, with nothing of the editor in it."""

import json
import shutil
import subprocess
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from string import Template
from tempfile import mkdtemp
from threading import Lock

import build

PORT = 8741
LOCK = Lock()
build.SITE = Path(mkdtemp()) / "site"
build.PAGE = Template(build.PAGE.template.replace("</body>", '<link rel="stylesheet" href="/edit.css"><script type="module" src="/edit.js"></script>\n</body>'))


def rebuild() -> None:
    build.main("drafts")
    shutil.copytree(build.HERE / "edit", build.SITE, dirs_exist_ok=True)


def blocks(text: str) -> list[tuple[int, int]]:
    """The lines each part of the page comes from, in order: the title, date and summary, then each paragraph, heading, list, table or figure."""
    head, body = text.split("\n\n", 1)
    lines, first = text.splitlines(), head.count("\n") + 2
    found = [(0, first - 1)]
    for token in build.markdown.parse(body):
        if token.level == 0 and token.map:
            start, end = (first + line for line in token.map)
            while not lines[end - 1].strip():  # a list also counts the empty lines after it
                end -= 1
            found.append((start, end))
    return found


def sources(text: str) -> list[str]:
    lines = text.splitlines()
    return ["\n".join(lines[start:end]) for start, end in blocks(text)]


def save(file: Path, at: int, old: str, new: str) -> str:
    """Puts new in the place of one part, and returns what went wrong, if anything did."""
    text = file.read_text()
    if sources(text)[at:at + 1] != [old]:
        return "The file has changed since this page was opened. Copy your text, then reload."
    lines, (start, end) = text.splitlines(), blocks(text)[at]
    new = new.strip("\n")
    lines[start:end if new.strip() else end + 1] = new.splitlines() if new.strip() else []
    file.write_text("\n".join(lines) + "\n")
    try:
        rebuild()
    except Exception as error:
        file.write_text(text)
        return f"Not saved, because the page could not be built: {error!r}"
    subprocess.run([sys.executable, build.HERE / "build.py"], check=True)
    return ""


class Editor(SimpleHTTPRequestHandler):
    def __init__(self, *args) -> None:
        super().__init__(*args, directory=build.SITE)

    def post(self) -> Path | None:
        return next((file for file in build.HERE.glob("*/*.md") if file.stem == self.path.split("/")[1]), None)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def reply(self, status: int, body: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode())

    def do_GET(self) -> None:
        with LOCK:
            if self.path.endswith("/sources") and self.post():
                return self.reply(200, json.dumps(sources(self.post().read_text())))
            if self.path.endswith("/"):
                rebuild()
            super().do_GET()

    def do_POST(self) -> None:
        host = self.headers["Host"]  # another website open in the browser must not be able to write here
        if host not in (f"127.0.0.1:{PORT}", f"localhost:{PORT}") or self.headers["Origin"] != f"http://{host}" or not self.post():
            return self.reply(403, "Refused")
        change = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        with LOCK:
            problem = save(self.post(), change["at"], change["old"], change["new"])
        self.reply(409 if problem else 200, problem)


if __name__ == "__main__":
    print(f"Edit mode: http://127.0.0.1:{PORT}/ (Ctrl+C stops it)")
    ThreadingHTTPServer(("127.0.0.1", PORT), Editor).serve_forever()

"""Run the code of the site pages and compare it with the output shown there.

A `udav run` block is a program and `bash run` is a udav command; the `text` block
that follows either is its output; a silent run needs none. `run error` expects a
failure. A block with title="name" is saved under that name for the rest of the page,
and one marked `result` is compared with that file instead. `<!-- stdin ... -->` is
the input of the next run.
"""

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "website" / "src" / "content" / "docs"

_PART = re.compile(
    r"^<!-- stdin\n(?P<stdin>.*?)^-->$|^```(?P<info>[^\n]*)\n(?P<body>.*?)^```$",
    re.MULTILINE | re.DOTALL,
)

# A terminal shows what the user types; a pipe does not, so echo it.
_LAUNCHER = """\
import builtins, sys

def input(prompt=""):
    print(prompt, end="", flush=True)
    line = sys.stdin.readline().rstrip("\\n")
    print(line)
    return line

builtins.input = input
from udav.cli import main
sys.exit(main(sys.argv[1:]))
"""


class PageExamples(unittest.TestCase):
    def test_examples_print_what_the_pages_show(self):
        folders = "getting-started", "language", "tools", "reference"
        pages = [
            page
            for locale in (DOCS, DOCS / "en")
            for folder in folders
            for page in sorted(locale.glob(f"{folder}/*.md"))
        ]
        self.assertTrue(pages)
        for page in pages:
            with self.subTest(page=page.relative_to(DOCS).as_posix()):
                self._check(page.read_text(encoding="utf-8"))

    def _check(self, text):
        stdin, pending = "", None
        with tempfile.TemporaryDirectory() as folder:
            folder = os.path.realpath(folder)
            for part in _PART.finditer(text):
                if part["stdin"] is not None:
                    stdin = part["stdin"]
                    continue
                language, *meta = part["info"].split() or [""]
                title = re.search(r'title="(.+?)"', part["info"])
                if pending == "" and language != "text":
                    pending = None
                if pending is not None:
                    # The command to type may stand between a program and its output.
                    if language == "bash" and "run" not in meta:
                        continue
                    self.assertEqual(language, "text", "a run block needs a text block after it")
                    self.assertEqual(pending, part["body"])
                    pending = None
                    continue
                name = title[1] if title else "програма.udav"
                if "result" in meta:
                    written = Path(folder, name).read_text(encoding="utf-8")
                    self.assertEqual(written, part["body"])
                    continue
                if title or language == "udav":
                    path = Path(folder, name)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(part["body"], encoding="utf-8")
                if "run" in meta:
                    args = part["body"].split()[1:] if language == "bash" else [name]
                    pending = self._run(args, folder, stdin, failing="error" in meta)
                    stdin = ""
        self.assertIn(pending, (None, ""), "a run block needs a text block after it")

    def _run(self, args, folder, stdin, failing):
        result = subprocess.run(
            [sys.executable, "-c", _LAUNCHER, *args],
            cwd=folder,
            env=os.environ | {"PYTHONPATH": str(ROOT / "src")},
            input=stdin,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode != 0, failing, result.stdout)
        return result.stdout.replace(folder + os.sep, "/проєкт/")


if __name__ == "__main__":
    unittest.main()

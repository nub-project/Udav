import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SOURCE = '''підключи геометрія
із геометрія підключи площа як квадрат

ліміт = 3

клас Кіт:
    імʼя_за_умовчанням = "Мурчик"

    функція __init__(своє, ім_я):
        своє.ім_я = ім_я

    функція нявкни(своє):
        """Кіт нявкає."""
        поверни своє.ім_я

функція головна():
    спробуй:
        "🐍"; кіт = Кіт("а")
        друкуй(кіт.нявкни(), ліміт, квадрат(2), геометрія.площа(1))
    перехопи ValueError як помилка:
        друкуй(помилка)
'''

GEOMETRY = "# модуль\nфункція площа(сторона):\n    поверни сторона * сторона\n"


def frame(message):
    body = json.dumps({"jsonrpc": "2.0", **message}).encode()
    return b"Content-Length: %d\r\n\r\n%s" % (len(body), body)


def talk(messages):
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    result = subprocess.run(
        [sys.executable, "-m", "udav", "lsp"],
        input=b"".join(map(frame, messages)), capture_output=True, env=env, timeout=30,
    )
    replies, data = [], result.stdout
    while data:
        header, _, data = data.partition(b"\r\n\r\n")
        length = int(header.split(b":")[1])
        replies.append(json.loads(data[:length]))
        data = data[length:]
    return result, replies


class ServerTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="удав з пробілом ")
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name).resolve()
        (self.directory / "геометрія.udav").write_text(GEOMETRY, encoding="utf-8")
        self.uri = (self.directory / "кіт.udav").as_uri()

    def ask(self, source, *requests, changes=(), uri=None):
        uri = uri or self.uri
        document = {"uri": uri, "text": source}
        messages = [
            {"id": 0, "method": "initialize", "params": {}},
            {"method": "initialized", "params": {}},
            {"method": "textDocument/didOpen", "params": {"textDocument": document}},
        ]
        for text in changes:
            messages.append({"method": "textDocument/didChange",
                             "params": {"textDocument": {"uri": uri}, "contentChanges": [{"text": text}]}})
        for number, (method, params) in enumerate(requests, 1):
            messages.append({"id": number, "method": method,
                             "params": {"textDocument": {"uri": uri}, **params}})
        messages += [{"id": 99, "method": "shutdown"}, {"method": "exit"}]
        result, replies = talk(messages)
        self.assertEqual((result.returncode, result.stderr), (0, b""))
        published = [r["params"]["diagnostics"] for r in replies if "method" in r]
        return published, {r["id"]: r for r in replies if "id" in r}

    def position(self, source, needle, within=0):
        """The LSP position of a place inside the first `needle`."""
        before = source[: source.index(needle) + within]
        line = before.rpartition("\n")[2]
        return {"line": before.count("\n"), "character": len(line.encode("utf-16-le")) // 2}

    def definition(self, needle, within=0):
        params = {"position": self.position(SOURCE, needle, within)}
        _, replies = self.ask(SOURCE, ("textDocument/definition", params))
        found = replies[1]["result"]
        return found and (found["uri"], found["range"]["start"])

    def here(self, needle, within=0):
        return self.uri, self.position(SOURCE, needle, within)

    def test_diagnostics_come_and_go(self):
        published, _ = self.ask('друкуй("🐍"\n', changes=['друкуй("🐍")\n'])
        self.assertEqual(published[0][0]["message"], "дужку '(' не закрито")
        self.assertEqual(published[0][0]["range"]["start"], {"line": 0, "character": 6})
        self.assertEqual(published[1], [])

    def test_errors_of_the_compiler(self):
        published, _ = self.ask("поверни 1\n")
        self.assertIn("return", published[0][0]["message"])

    def test_test_blocks_are_checked_in_test_files_only(self):
        source = 'тест "а":\n    переконайся правда\n'
        published, _ = self.ask(source, uri=(self.directory / "а.test.udav").as_uri())
        self.assertEqual(published, [[]])
        published, _ = self.ask(source)
        self.assertTrue(published[0])

    def test_program_is_not_run(self):
        published, _ = self.ask('open("слід.txt", "w")\n')
        self.assertEqual(published, [[]])
        self.assertFalse((self.directory / "слід.txt").exists())

    def test_definition(self):
        self.assertEqual(self.definition('Кіт("а")'), self.here("Кіт:"))
        self.assertEqual(self.definition("ліміт, квадрат"), self.here("ліміт = 3"))
        self.assertEqual(self.definition("помилка)"), self.here("помилка:"))
        self.assertEqual(self.definition("своє.ім_я\n", 5), self.here("своє.ім_я = ", 5))
        self.assertEqual(self.definition("ім_я\n\n    функція нявкни"), self.here("ім_я):"))

    def test_definition_in_another_module(self):
        module = (self.directory / "геометрія.udav").as_uri()
        function = module, {"line": 1, "character": 8}
        self.assertEqual(self.definition("квадрат(2)"), function)
        self.assertEqual(self.definition("геометрія.площа", 10), function)
        self.assertEqual(self.definition("геометрія.площа"), (module, {"line": 0, "character": 0}))

    def test_definition_stays_after_a_syntax_error(self):
        source = "х = 1\nдрукуй(х)\n"
        params = {"position": {"line": 1, "character": 7}}
        _, replies = self.ask(source, ("textDocument/definition", params), changes=[source + "(\n"])
        self.assertEqual(replies[1]["result"]["range"]["start"], {"line": 0, "character": 0})

    def test_no_plain_lookup_after_a_dot(self):
        source = 'х = 1\nа = [х]\nа[0].х\nа.б.х\n'
        for needle in ("[0].х", "б.х"):
            position = self.position(source, needle, len(needle) - 1)
            _, replies = self.ask(source, ("textDocument/definition", {"position": position}))
            self.assertIsNone(replies[1]["result"], needle)

    def test_py_module_wins(self):
        (self.directory / "геометрія.py").write_text("", "utf-8")
        self.assertEqual(self.definition("квадрат(2)")[0], self.uri)

    def test_symbols_while_the_text_is_broken(self):
        source = "функція привітати_друга():\n    пропусти\n"
        _, replies = self.ask(
            source, ("textDocument/documentSymbol", {}), changes=["друкуй(\n" + source]
        )
        (found,) = replies[1]["result"]
        self.assertEqual(found["selectionRange"]["end"], {"line": 0, "character": 23})
        self.assertEqual(found["range"]["end"], {"line": 1, "character": 12})

    def test_hover(self):
        def value(needle, source=SOURCE):
            params = {"position": self.position(source, needle)}
            _, replies = self.ask(source, ("textDocument/hover", params))
            return replies[1]["result"] and replies[1]["result"]["contents"]["value"]

        self.assertEqual(value("спробуй"), "`спробуй` — `try` у Python")
        self.assertEqual(value("друкуй"), "`друкуй` — `print` у Python")
        self.assertEqual(value("нявкни()"), None)
        self.assertEqual(value("нявкни(своє)"), None)
        self.assertEqual(value('Кіт("а")'), "```udav\nклас Кіт:\n```")
        self.assertEqual(value("серед", "для і серед (\n"), "`серед` — `in` у Python")
        self.assertEqual(value("обери", "обери = 1\n"), None)

    def test_symbols(self):
        _, replies = self.ask(SOURCE, ("textDocument/documentSymbol", {}))
        found = replies[1]["result"]
        self.assertEqual([s["name"] for s in found], ["ліміт", "Кіт", "головна"])
        self.assertEqual(
            [s["name"] for s in found[1]["children"]],
            ["імʼя_за_умовчанням", "__init__", "нявкни"],
        )

    def test_formatting(self):
        (self.directory / ".editorconfig").write_text("[*.udav]\nindent_size = 2\n", "utf-8")
        _, replies = self.ask('якщо правда:\r\n        друкуй ( "🐍" )\r\n', ("textDocument/formatting", {}))
        self.assertEqual(replies[1]["result"][0]["newText"], 'якщо правда:\n  друкуй("🐍")\n')
        _, replies = self.ask("друкуй(\n", ("textDocument/formatting", {}))
        self.assertEqual(replies[1]["result"], [])

    def test_unknown_request(self):
        _, replies = self.ask("", ("textDocument/completion", {}))
        self.assertEqual(replies[1]["error"]["code"], -32601)

    def test_end_of_input_stops_the_server(self):
        result, replies = talk([{"id": 0, "method": "initialize", "params": {}}])
        self.assertEqual(result.returncode, 1)
        self.assertIn("capabilities", replies[0]["result"])

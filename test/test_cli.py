import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from udav import __version__
from udav.words import BUILTINS

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"


def udav(*args, stdin="", cwd=ROOT, **env):
    # An inherited UTF-8 setting would hide the encoding bugs of Windows pipes.
    inherited = {
        name: value
        for name, value in os.environ.items()
        if name not in ("PYTHONUTF8", "PYTHONIOENCODING")
    }
    return subprocess.run(
        [sys.executable, "-m", "udav", *map(str, args)],
        input=stdin,
        capture_output=True,
        encoding="utf-8",
        cwd=cwd,
        env={**inherited, "PYTHONPATH": str(ROOT / "src"), **env},
        timeout=30,
    )


class ExamplesTest(unittest.TestCase):
    OUTPUT = {
        "example_0": ("", "# 1 текст\n"),
        "example_1": ("7\n", "Введіть число: 49\n"),
        "example_2": ("", "Привіт\nСвіт\n"),
        "example_3": ("2\n", "Введіть число: " + "Привіт, Світ!\n" * 3),
        "example_4": ("", "Привіт, Юзер!\n"),
        "example_6": ("", "Лорд каже: Гав!\nПлюша каже: Няв!\n"),
    }
    RANDOM = {
        "example_5": "3\n1\n5\n9\n",
        "example_7": "",
    }

    def test_every_example_is_listed(self):
        self.assertEqual(
            {path.stem for path in EXAMPLES.glob("*.udav")},
            self.OUTPUT.keys() | self.RANDOM.keys(),
        )

    def test_output(self):
        for name, (stdin, stdout) in self.OUTPUT.items():
            with self.subTest(name):
                result = udav(EXAMPLES / f"{name}.udav", stdin=stdin)
                self.assertEqual((result.returncode, result.stderr), (0, ""))
                self.assertEqual(result.stdout, stdout)

    def test_random(self):
        for name, stdin in self.RANDOM.items():
            with self.subTest(name):
                result = udav(EXAMPLES / f"{name}.udav", stdin=stdin)
                self.assertEqual((result.returncode, result.stderr), (0, ""))


class CliTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)

    def program(self, source, name="програма.udav", encoding="utf-8"):
        path = self.directory / name
        path.write_text(source, encoding=encoding)
        return path

    def assert_output(self, result, stdout, code=0):
        self.assertEqual((result.returncode, result.stderr), (code, ""))
        self.assertEqual(result.stdout, stdout)

    def assert_error(self, result, code, *fragments):
        self.assertEqual((result.returncode, result.stdout), (code, ""))
        for fragment in fragments:
            self.assertIn(fragment, result.stderr)

    def test_builtin_aliases(self):
        names = ", ".join(BUILTINS)
        originals = ", ".join(BUILTINS.values())
        path = self.program(f"переконайся ({names}) == ({originals})\n")
        self.assert_output(udav(path), "")

    def test_builtin_words_stay_ordinary_names(self):
        path = self.program(
            "клас Т:\n"
            "    рядок = 'а'\n"
            "функція f(рядок):\n"
            "    поверни рядок\n"
            "список = [Т.рядок, f(рядок='б')]\n"
            "друкуй(список)\n"
        )
        self.assert_output(udav(path), "['а', 'б']\n")

    def test_arguments(self):
        path = self.program("підключи sys\nдрукуй(sys.argv[1:], __name__)\n")
        self.assert_output(
            udav(path, "--help", "--check", "ї"), "['--help', '--check', 'ї'] __main__\n"
        )

    def test_repository_script(self):
        path = self.program(
            "підключи sys\n"
            f"друкуй(sys.argv[1:], {str(ROOT / 'tools')!r} серед sys.path)\n"
        )
        result = subprocess.run(
            [sys.executable, ROOT / "tools" / "udav.py", path, "ї"],
            capture_output=True,
            encoding="utf-8",
            cwd=self.directory,
            timeout=30,
        )
        self.assert_output(result, "['ї'] False\n")

    def test_exit_code(self):
        self.assertEqual(udav(self.program("кинь SystemExit(3)\n")).returncode, 3)
        self.assert_error(
            udav(self.program("кинь ValueError('погано')\n")), 1, "ValueError: погано"
        )

    def test_utf8_regardless_of_the_environment(self):
        path = self.program("підключи sys\nдрукуй(запитай())\nдрукуй('є', file=sys.stderr)\n")
        result = udav(path, stdin="їжак ☂\n", PYTHONIOENCODING="cp1251")
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "їжак ☂\n", "є\n"))

    def test_byte_order_mark(self):
        path = self.program("друкуй(1)\n", encoding="utf-8-sig")
        self.assert_output(udav(path), "1\n")

    def test_imports_python_module_next_to_the_program(self):
        self.program("x = 5\n", name="сусід.py")
        path = self.program("підключи сусід\nдрукуй(сусід.x)\n")
        with tempfile.TemporaryDirectory() as elsewhere:
            self.assert_output(udav(path, cwd=elsewhere), "5\n")

    def test_check_does_not_run(self):
        self.assert_output(udav("--check", self.program("друкуй(1)\nкинь SystemExit(3)\n")), "")

    def test_syntax_errors(self):
        cases = {
            "пропущена двокрапка": ("x = 1\nякщо x\n    пропусти\n", 2, "пропущено ':'"),
            "незакрита дужка": ("друкуй(1\n", 1, "дужку '(' не закрито"),
            "незакрита лапка": ('x = """\n', 1, "рядок у потрійних лапках не закрито"),
            "неправильний відступ": ("якщо правда:\n        x = 1\n    y = 2\n", 3, "відступ не збігається з жодним із зовнішніх рівнів"),
        }
        for name, (source, line, message) in cases.items():
            path = self.program(source)
            for args in ((path,), ("--check", path)):
                with self.subTest(name, args=args):
                    location = f'Файл "{path}", рядок {line}\n'
                    result = udav(*args)
                    self.assert_error(result, 1, location, f"Error: {message}\n")
                    self.assertNotIn("Traceback", result.stderr)

    def test_unreadable_file(self):
        missing = self.directory / "немає.udav"
        self.assert_error(udav(missing), 1, "не вдалося відкрити файл", "немає.udav")
        self.assert_error(udav("--check", missing), 1, "не вдалося відкрити файл")
        path = self.program("друкуй('ї')\n", encoding="cp1251")
        self.assert_error(udav(path), 1, "UTF-8")

    def test_version_and_help(self):
        self.assert_output(udav("--version"), f"udav {__version__}\n")
        result = udav("--help")
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        self.assertIn("--check", result.stdout)

    def test_wrong_invocation(self):
        for args in ((), ("--check",), ("--check", "a", "b"), ("--невідомо",), ("--version", "x")):
            with self.subTest(args=args):
                self.assert_error(udav(*args), 2, "udav --help")


if __name__ == "__main__":
    unittest.main()

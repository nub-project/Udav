import ast
import importlib.util
import subprocess
import sys
import tempfile
import unittest
import warnings
from pathlib import Path

from test.test_cli import RUN, udav
from udav.convert import ConversionError, python_to_udav, udav_to_python

STDLIB = (
    "argparse",
    "dataclasses",
    "textwrap",
    "heapq",
    "shlex",
    "configparser",
    "difflib",
    "fractions",
    "contextlib",
    "string",
)


class BothWaysTest(unittest.TestCase):
    """Cases that read the same in both directions."""

    def assert_pair(self, python, udav_source):
        self.assertEqual(python_to_udav(python), udav_source)
        self.assertEqual(udav_to_python(udav_source), python)

    def test_keywords_comments_and_layout(self):
        self.assert_pair(
            "from . import x  # if in print\n"
            "if x  is not None:   # self\n"
            "    print( 'if print' , f'{not x} {len(x)!r:>{int(x)}}')\n",
            "із . підключи x  # if in print\n"
            "якщо x  це не нічого:   # self\n"
            "    друкуй( 'if print' , f'{не x} {довжина(x)!r:>{ціле(x)}}')\n",
        )

    def test_soft_keywords(self):
        self.assert_pair(
            "match = 1\n"
            "match match:\n"
            "    case 2: pass\n"
            "    case _:\n"
            "        case = match\n",
            "match = 1\n"
            "обери match:\n"
            "    case 2: пропусти\n"
            "    випадок _:\n"
            "        case = match\n",
        )

    def test_keyword_glued_to_a_number(self):
        with warnings.catch_warnings(action="ignore"):
            self.assertEqual(python_to_udav("x = 1if x else 2\n"), "x = 1 якщо x інакше 2\n")
            self.assertEqual(python_to_udav("y = 0xfor x\n"), "y = 0xf або x\n")

    def test_own_variables_attributes_and_keyword_arguments_stay(self):
        self.assert_pair(
            "list = []\nprint(list, a.print, f(str=int))\n",
            "list = []\nдрукуй(list, a.print, f(str=ціле))\n",
        )

    def test_parameter_hides_the_builtin_only_inside_its_function(self):
        self.assert_pair(
            "def f(list, x=list):\n    return list\nlist()\n",
            "функція f(list, x=список):\n    поверни list\nсписок()\n",
        )

    def test_local_of_an_enclosing_function(self):
        self.assert_pair(
            "def f():\n    len = 1\n    def g():\n        return len\nlen('')\n",
            "функція f():\n    len = 1\n    функція g():\n        поверни len\nдовжина('')\n",
        )

    def test_class_names_are_invisible_to_methods(self):
        self.assert_pair(
            "class A:\n    str = 1\n    b = str\n    def f(self):\n        return str(self)\n",
            "клас A:\n    str = 1\n    b = str\n    функція f(своє):\n        поверни рядок(своє)\n",
        )

    def test_comprehension_variable(self):
        self.assert_pair(
            "def f(x):\n    return [str for str in x], str(x)\n",
            "функція f(x):\n    поверни [str для str серед x], рядок(x)\n",
        )

    def test_global_binding(self):
        self.assert_pair(
            "def f():\n    global print\n    print = 1\ndef g():\n    print()\n",
            "функція f():\n    глобально print\n    print = 1\nфункція g():\n    print()\n",
        )

    def test_builtin_read_before_the_module_rebinds_it(self):
        self.assert_pair("str = str('a')\nprint(str)\n", "str = рядок('a')\nдрукуй(str)\n")

    def test_self(self):
        self.assert_pair(
            "class A:\n    def f(self, ї):\n        self.x = ї; return lambda: self.self\n",
            "клас A:\n    функція f(своє, ї):\n        своє.x = ї; поверни лямбда: своє.self\n",
        )


class ToPythonTest(unittest.TestCase):
    def test_own_variable_with_a_udav_name_stays(self):
        source = "список = [1]\nдрукуй(список)\nx.рядок(довжина=1)\n"
        self.assertEqual(udav_to_python(source), "список = [1]\nprint(список)\nx.рядок(довжина=1)\n")

    def test_self_stays_when_the_file_has_both(self):
        source = "self = 1\nфункція f(своє):\n    поверни своє, self\n"
        self.assertEqual(udav_to_python(source), "self = 1\ndef f(своє):\n    return своє, self\n")

    def test_builtin_read_by_the_statement_that_rebinds_it(self):
        cases = (
            ("клас список(список): пропусти\n", "class список(list): pass\n"),
            ("функція рядок(x=рядок): пропусти\n", "def рядок(x=str): pass\n"),
            ("для рядок серед рядок(1): пропусти\n", "for рядок in str(1): pass\n"),
            ("маючи f(список) як список: пропусти\n", "with f(list) as список: pass\n"),
            ("(список := список(x))\n", "(список := list(x))\n"),
            ("рядок: рядок = рядок(5)\n", "рядок: str = str(5)\n"),
        )
        for source, python in cases:
            with self.subTest(source):
                self.assertEqual(udav_to_python(source), python)

    def test_annotation_without_a_value_binds_only_in_a_function(self):
        python = udav_to_python("клас Токен:\n    рядок: ціле\n    текст: рядок\n")
        self.assertEqual(python, "class Токен:\n    рядок: int\n    текст: str\n")
        namespace = {}
        exec(python, namespace)
        self.assertEqual(namespace["Токен"].__annotations__, {"рядок": int, "текст": str})
        source = "функція f():\n    рядок: ціле\n    поверни рядок\n"
        self.assertEqual(udav_to_python(source), "def f():\n    рядок: int\n    return рядок\n")

    def test_converted_class_named_like_its_base_runs(self):
        namespace = {}
        exec(udav_to_python("клас список(список): пропусти\nx = список([1])\n"), namespace)
        self.assertEqual(namespace["x"], [1])

    def test_builtin_whose_python_name_is_taken(self):
        with self.assertRaises(ConversionError) as caught:
            udav_to_python("print = 1\nдрукуй(print)\n\nдрукуй(2)\n")
        self.assertIn("друкуй → print (рядки: 2, 4)", str(caught.exception))


class ToUdavTest(unittest.TestCase):
    def test_udav_words_are_refused_with_their_lines(self):
        with self.assertRaises(ConversionError) as caught:
            python_to_udav("серед = 1\nx.друкуй(своє=серед)\nf'{обери}'\n")
        for line in ("серед (рядки: 1, 2)", "друкуй (рядки: 2)", "своє (рядки: 2)", "обери (рядки: 3)"):
            self.assertIn(line, str(caught.exception))

    def test_words_in_strings_and_comments_are_allowed(self):
        self.assertEqual(python_to_udav("x = 'серед'  # друкуй\n"), "x = 'серед'  # друкуй\n")

    def test_star_import_may_replace_builtins(self):
        source = "from rich import *\nif x: print()\n"
        self.assertEqual(python_to_udav(source), "із rich підключи *\nякщо x: print()\n")


class StandardLibraryTest(unittest.TestCase):
    def test_round_trip(self):
        converted = ""
        for name in STDLIB:
            with self.subTest(name):
                path = Path(importlib.util.find_spec(name).origin)
                source = path.read_text(encoding="utf-8")
                udav_source = python_to_udav(source)
                converted += udav_source
                self.assertEqual(
                    ast.dump(ast.parse(udav_to_python(udav_source))), ast.dump(ast.parse(source))
                )
        for word in ("своє.", "список(", "довжина(", "друкуй(", "ціле(", "функція "):
            self.assertIn(word, converted)


class CommandTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)

    def file(self, name, data):
        path = self.directory / name
        path.write_bytes(data.encode() if isinstance(data, str) else data)
        return path

    def assert_refused(self, source, target, code, *fragments):
        result = udav(source, "-o", target)
        self.assertEqual((result.returncode, result.stdout), (code, ""))
        for fragment in fragments:
            self.assertIn(fragment, result.stderr)

    def test_converts_by_extension_keeping_bom_and_line_endings(self):
        python = self.file("a.py", "\ufeffif True:\r\n    print(1)\r\n")
        result = udav(python, "-o", self.directory / "b.udav")
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))
        self.assertEqual(
            (self.directory / "b.udav").read_bytes(),
            "\ufeffякщо правда:\r\n    друкуй(1)\r\n".encode(),
        )
        udav(self.directory / "b.udav", "-o", self.directory / "c.py")
        self.assertEqual((self.directory / "c.py").read_bytes(), python.read_bytes())

    def test_converted_programs_run_in_plain_python(self):
        for program in RUN.glob("*.udav"):
            expected = program.with_suffix(".expected")
            if not expected.exists():
                continue
            with self.subTest(program.stem):
                target = self.directory / f"{program.stem}.py"
                self.assertEqual(udav(program, "-o", target).returncode, 0)
                stdin = program.with_suffix(".stdin")
                result = subprocess.run(
                    [sys.executable, "-X", "utf8", target],
                    input=stdin.read_text(encoding="utf-8") if stdin.exists() else "",
                    capture_output=True,
                    encoding="utf-8",
                    timeout=30,
                )
                self.assertEqual(result.stdout, expected.read_text(encoding="utf-8"))

    def test_errors_write_nothing(self):
        target = self.directory / "out"
        self.assert_refused(
            self.file("a.py", "серед = 1\n"), f"{target}.udav", 1, "a.py", "серед (рядки: 1)"
        )
        self.assert_refused(self.file("b.py", "if x\n"), f"{target}.udav", 1, "пропущено ':'")
        self.assert_refused(self.file("c.udav", "якщо x\n"), f"{target}.py", 1, "пропущено ':'")
        self.assert_refused(self.directory / "d.udav", f"{target}.py", 1, "не вдалося відкрити")
        self.assert_refused(self.file("e.py", b"x = '\xff'\n"), f"{target}.udav", 1, "UTF-8")
        self.assert_refused(self.file("f.test.udav", ""), f"{target}.py", 2, "тестовим файлом")
        self.assert_refused(self.file("g.py", ""), f"{target}.txt", 2, "лише у файл .udav")
        self.assertEqual(list(self.directory.glob("out*")), [])

    def test_other_targets_are_arguments_of_the_program(self):
        program = self.file("a.udav", "підключи sys\nдрукуй(sys.argv[1:])\n")
        self.assertEqual(udav(program, "-o", "x.txt").stdout, "['-o', 'x.txt']\n")


if __name__ == "__main__":
    unittest.main()

import re
import tempfile
import unittest
from pathlib import Path

from tests.test_cli import ROOT, udav

HEADER = "Трасування (найновіший виклик останній):\n"


class ProgramTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)

    def write(self, name, source):
        path = self.directory / name
        path.write_text(source, encoding="utf-8")
        return path


class ErrorTest(ProgramTest):
    def run_program(self, source):
        result = udav(self.write("програма.udav", source))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertNotIn(str(ROOT / "udav"), result.stderr)
        self.assertNotIn("<frozen", result.stderr)
        return result.stderr

    def assert_frame(self, stderr, line, source, marked, name="програма.udav"):
        """Check a frame's line number, original source and the span under its markers."""
        frame = re.search(
            rf'Файл "[^"\n]*{re.escape(name)}", рядок {line}, у .+\n'
            r"    (.*)\n(?:( *[~^]+) *\n)?",
            stderr,
        )
        self.assertIsNotNone(frame, stderr)
        self.assertEqual(frame[1], source)
        markers = frame[2]
        self.assertIsNotNone(markers, stderr)
        self.assertEqual(frame[1][len(markers) - len(markers.lstrip()) - 4 : len(markers) - 4], marked)

    def assert_explains(self, expression, marked, message, setup=""):
        # The keywords and the Cyrillic text before the expression move its columns.
        line = f"якщо не неправда та 'ї': {expression}"
        with self.subTest(expression):
            stderr = self.run_program(f"{setup}{line}\n")
            self.assertTrue(stderr.startswith(HEADER), stderr)
            self.assert_frame(stderr, setup.count("\n") + 1, line, marked)
            self.assertEqual(stderr.splitlines()[-1], message)

    def test_name_error(self):
        self.assert_explains("друкуй(невідома)", "невідома", "NameError: назву 'невідома' не визначено")
        self.assert_explains(
            "друкуй(значеня)",
            "значеня",
            "NameError: назву 'значеня' не визначено. Можливо, ви мали на увазі 'значення'?",
            "значення = 1\n",
        )
        stderr = self.run_program("функція f():\n    x += 1\nf()\n")
        self.assertIn("UnboundLocalError: локальна змінна 'x' ще не має значення\n", stderr)
        stderr = self.run_program(
            "функція f():\n    функція g():\n        поверни y\n    g()\n    y = 1\nf()\n"
        )
        self.assertIn("NameError: змінна 'y' із зовнішньої функції ще не має значення\n", stderr)

    def test_type_error(self):
        cases = [
            ("друкуй('а' + 1)", "'а' + 1", "не можна додати рядок і ціле", ""),
            ("друкуй(1.5 + 'а')", "1.5 + 'а'", "не можна додати дійсне і рядок", ""),
            ("x += 'а'", "x += 'а'", "не можна додати ціле і рядок", "x = 1\n"),
            ("f()", "f()", "f(): бракує обов'язкових аргументів: 'a', 'b'",
             "функція f(a, b): пропусти\n"),
            ("f(1, 2)", "f(1, 2)", "f() приймає позиційних аргументів: 1, а передано: 2",
             "функція f(a): пропусти\n"),
            ("f(1, 2, 3)", "f(1, 2, 3)",
             "f() приймає позиційних аргументів: від 1 до 2, а передано: 3",
             "функція f(a, b=1): пропусти\n"),
            ("f(б=1)", "f(б=1)", "f() не має аргументу 'б'", "функція f(): пропусти\n"),
            ("f(1, a=2)", "f(1, a=2)", "f(): аргумент 'a' передано двічі",
             "функція f(a): пропусти\n"),
            ("друкуй(довжина())", "довжина()", "довжина() приймає аргументів: 1, а передано: 0", ""),
            ("друкуй(ціле(1, 2, 3))", "ціле(1, 2, 3)",
             "ціле() приймає аргументів: щонайбільше 2, а передано: 3", ""),
            ("друкуй(діапазон())", "діапазон()",
             "діапазон() приймає аргументів: щонайменше 1, а передано: 0", ""),
            ("друкуй(round(1, 2, 3))", "round(1, 2, 3)",
             "round() приймає аргументів: щонайбільше 2, а передано: 3", ""),
            ("друкуй(sum())", "sum()", "sum() приймає аргументів: щонайменше 1, а передано: 0", ""),
            ("друкуй(open())", "open()", "open(): бракує обов'язкових аргументів: 'file'", ""),
            ("f(1, 2, b=3)", "f(1, 2, b=3)", "f() приймає позиційних аргументів: 1, а передано: 2",
             "функція f(a, *, b): пропусти\n"),
            ("x.append()", "x.append()", "список.append() приймає аргументів: 1, а передано: 0",
             "x = []\n"),
            ("Т(1)", "Т(1)", "Т() не приймає аргументів", "клас Т: пропусти\n"),
            ("друкуй(x())", "x()", "значення типу ціле не можна викликати як функцію", "x = 1\n"),
        ]
        for expression, marked, message, setup in cases:
            self.assert_explains(expression, marked, f"TypeError: {message}", setup)

    def test_value_error(self):
        self.assert_explains(
            "друкуй(ціле('ї'))", "ціле('ї')", "ValueError: ціле(): 'ї' не є цілим числом"
        )
        self.assert_explains(
            "друкуй(ціле('ї', 2))",
            "ціле('ї', 2)",
            "ValueError: ціле(): 'ї' не є цілим числом за основою 2",
        )
        self.assert_explains(
            "друкуй(дійсне('ї'))", "дійсне('ї')", "ValueError: дійсне(): 'ї' не є числом"
        )

    def test_zero_division_error(self):
        for operation in ("/", "//", "%"):
            self.assert_explains(
                f"друкуй(1 {operation} 0)", f"1 {operation} 0", "ZeroDivisionError: ділення на нуль"
            )
        self.assert_explains(
            "друкуй(0 ** -1)",
            "0 ** -1",
            "ZeroDivisionError: нуль не можна піднести до від'ємного степеня",
        )

    def test_index_error(self):
        for value, name in (("[]", "списку"), ("''", "рядка"), ("()", "кортежу")):
            self.assert_explains(
                "друкуй(x[0])", "x[0]", f"IndexError: індекс поза межами {name}", f"x = {value}\n"
            )
        self.assert_explains("x[0] = 1", "x[0]", "IndexError: індекс поза межами списку", "x = []\n")
        self.assert_explains(
            "друкуй(x.pop())",
            "x.pop()",
            "IndexError: не можна вийняти елемент із порожнього списку",
            "x = []\n",
        )

    def test_key_error(self):
        self.assert_explains("друкуй(x['ї'])", "x['ї']", "KeyError: немає ключа 'ї'", "x = {}\n")
        self.assert_explains(
            "друкуй(x.pop())",
            "x.pop()",
            "KeyError: не можна вийняти елемент із порожньої множини",
            "x = set()\n",
        )

    def test_attribute_error(self):
        self.assert_explains(
            "друкуй(нічого.x)", "нічого.x", "AttributeError: об'єкт типу нічого не має атрибута 'x'"
        )
        self.assert_explains(
            "друкуй(рядок.немає)", "рядок.немає", "AttributeError: тип рядок не має атрибута 'немає'"
        )
        self.assert_explains(
            "друкуй(os.немає)",
            "os.немає",
            "AttributeError: модуль 'os' не має атрибута 'немає'",
            "підключи os\n",
        )

    def test_module_not_found_error(self):
        # Python marks nothing under an import statement that fills its line.
        for source, message in (
            ("підключи немає", "немає модуля 'немає'"),
            ("із os.немає підключи x", "немає модуля 'os.немає': 'os' не є пакетом"),
        ):
            with self.subTest(source):
                stderr = self.run_program(f"x = 1\n{source}\n")
                self.assertIn(f"рядок 2, у <module>\n    {source}\n", stderr)
                self.assertEqual(stderr.splitlines()[-1], f"ModuleNotFoundError: {message}")

    def test_file_not_found_error(self):
        self.assert_explains(
            "друкуй(open('нема'))",
            "open('нема')",
            "FileNotFoundError: файл або теку не знайдено: 'нема'",
        )

    def test_unknown_messages_are_shown_as_is(self):
        cases = {
            "кинь RuntimeError('oops')": "RuntimeError: oops",
            "кинь ValueError('погано')": "ValueError: погано",
            "кинь NameError('моє')": "NameError: моє",
            "кинь KeyError": "KeyError",
            "кинь FileNotFoundError('моє')": "FileNotFoundError: моє",
            "друкуй(1 < 'а')": "TypeError: '<' not supported between instances of 'int' and 'str'",
            "клас Моя(Exception): пропусти\nкинь Моя('а')": "Моя: а",
            "клас Моя(KeyError): пропусти\nкинь Моя('текст')": "Моя: 'текст'",
            "кинь Exception('Traceback (most recent call last):')":
                "Exception: Traceback (most recent call last):",
        }
        for source, message in cases.items():
            with self.subTest(source):
                stderr = self.run_program(f"{source}\n")
                self.assertEqual(stderr.splitlines()[-1], message)

    def test_imported_module(self):
        self.write("модуль.udav", "функція f(x):\n    поверни не неправда та x.немає\n")
        stderr = self.run_program("підключи модуль\nякщо не неправда: модуль.f(1)\n")
        self.assert_frame(stderr, 2, "якщо не неправда: модуль.f(1)", "модуль.f(1)")
        self.assert_frame(
            stderr, 2, "поверни не неправда та x.немає", "x.немає", name="модуль.udav"
        )

    def test_error_while_importing(self):
        self.write("модуль.udav", "якщо не неправда: 1 / 0\n")
        stderr = self.run_program("підключи модуль\n")
        self.assert_frame(stderr, 1, "якщо не неправда: 1 / 0", "1 / 0", name="модуль.udav")

    def test_syntax_error_while_importing_shows_no_internal_frames(self):
        self.write("модуль.udav", "якщо x\n    пропусти\n")
        stderr = self.run_program("підключи модуль\n")
        self.assertNotIn("ast.py", stderr)
        self.assertEqual(stderr.splitlines()[-1], "SyntaxError: пропущено ':'")

    def test_library_frames_are_kept(self):
        stderr = self.run_program("підключи json\njson.loads('{')\n")
        self.assertIn("decoder.py", stderr)
        self.assertIn("json.decoder.JSONDecodeError: ", stderr)

    def test_chained_exceptions_and_notes(self):
        stderr = self.run_program(
            "спробуй:\n    1 / 0\nперехопи ZeroDivisionError як e:\n"
            "    помилка = KeyError('а')\n    помилка.add_note('нотатка')\n    кинь помилка із e\n"
        )
        self.assertIn("ZeroDivisionError: ділення на нуль\n", stderr)
        self.assertIn("Наведений вище виняток став прямою причиною такого:", stderr)
        self.assertTrue(stderr.endswith("KeyError: немає ключа 'а'\nнотатка\n"), stderr)
        stderr = self.run_program("спробуй:\n    1 / 0\nперехопи ZeroDivisionError:\n    x\n")
        self.assertIn("Під час обробки наведеного вище винятку стався інший:", stderr)
        self.assertNotIn("Traceback", stderr)

    def test_exception_group(self):
        stderr = self.run_program(
            "спробуй:\n    1 / 0\nперехопи ZeroDivisionError як e:\n"
            "    кинь ExceptionGroup('група', [e])\n"
        )
        self.assertIn("Трасування групи винятків", stderr)
        self.assertIn("ExceptionGroup: група (1 sub-exception)", stderr)
        self.assertIn("ZeroDivisionError: ділення на нуль", stderr)

    def test_recursion(self):
        stderr = self.run_program("функція f():\n    f()\nf()\n")
        self.assertIn("[Попередній рядок повторено ще разів: ", stderr)

    def test_output_comes_before_the_traceback(self):
        result = udav(self.write("програма.udav", "друкуй('до')\n1 / 0\n"))
        self.assertEqual(result.stdout, "до\n")


if __name__ == "__main__":
    unittest.main()

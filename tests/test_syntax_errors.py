import unittest

from tests.test_cli import udav
from tests.test_errors import ProgramTest

# The keywords and the Cyrillic text before an error move its columns.
PREFIX = "якщо не неправда та 'ї': "


class SyntaxErrorTest(ProgramTest):
    def assert_syntax_error(self, source, line, marked, message, column=None):
        """Check what running, --check and importing a broken file print.

        The markers must be under `marked`, found at `column` or at its last occurrence.
        """
        text = source.split("\n")[line - 1]
        start = text.rindex(marked) if column is None else column
        # Python drops the indentation of the quoted line.
        indent = len(text) - len(text.lstrip())
        markers = " " * (4 + start - indent) + "^" * len(marked)
        program = self.write("програма.udav", source)
        module = self.write("модуль.udav", source)
        importer = self.write("головна.udav", "підключи модуль\n")
        cases = ((program, (program,)), (program, ("--check", program)), (module, (importer,)))
        for broken, args in cases:
            with self.subTest(source, args=args):
                result = udav(*args)
                self.assertEqual((result.returncode, result.stdout), (1, ""), result.stderr)
                expected = (
                    f'  Файл "{broken}", рядок {line}\n    {text.lstrip()}\n{markers}\n{message}\n'
                )
                self.assertTrue(result.stderr.endswith(expected), result.stderr)
                if broken == program:
                    self.assertEqual(result.stderr, expected)
                else:
                    self.assertNotIn("translate.py", result.stderr)

    def test_missing_colon(self):
        message = "SyntaxError: пропущено ':'"
        # Python marks what stands where the colon had to be: here a comment.
        self.assert_syntax_error(
            "x = 1\nякщо x та не неправда # ї\n    пропусти\n", 2, "# ї", message
        )
        self.assert_syntax_error("клас Ї\n    пропусти\n", 1, " ", message, column=6)

    def test_unclosed_bracket(self):
        for bracket in "([{":
            self.assert_syntax_error(
                f"x = 1\n{PREFIX}друкуй{bracket}x,\nякщо x: пропусти\n",
                2,
                bracket,
                f"SyntaxError: дужку '{bracket}' не закрито",
            )

    def test_wrong_bracket(self):
        self.assert_syntax_error(f"{PREFIX}x = 1)\n", 1, ")", "SyntaxError: зайва дужка ')'")
        self.assert_syntax_error(
            f"{PREFIX}x = (1]\n",
            1,
            "]",
            "SyntaxError: дужка ']' не відповідає відкритій дужці '('",
        )
        self.assert_syntax_error(
            f"x = (\n{PREFIX}1]\n",
            2,
            "]",
            "SyntaxError: дужка ']' не відповідає відкритій дужці '(' у рядку 1",
        )

    def test_unclosed_quote(self):
        for literal in ("'а", '"а', "f'а"):
            self.assert_syntax_error(
                f"{PREFIX}x = {literal}\n",
                1,
                literal[:1],
                "SyntaxError: рядок не закрито лапкою",
                column=len(PREFIX) + 4,
            )
        for quotes in ('"' * 3, "f" + '"' * 3):
            self.assert_syntax_error(
                f"{PREFIX}x = {quotes}\nа\n",
                1,
                quotes[:1],
                "SyntaxError: рядок у потрійних лапках не закрито",
                column=len(PREFIX) + 4,
            )
        self.assert_syntax_error(
            f"{PREFIX}x = f'{{'\n", 1, "'", "SyntaxError: у f-рядку бракує '}'"
        )

    def test_missing_block(self):
        cases = {
            "якщо правда:\nдрукуй(1)\n": (2, "друкуй", "після 'якщо' (рядок 1)"),
            "функція f():\nпропусти\n": (2, "пропусти", "після заголовка функції (рядок 1)"),
            "клас Т:\nпропусти\n": (2, "пропусти", "після заголовка класу (рядок 1)"),
        }
        cases["спробуй:\n    пропусти\nперехопи* ValueError:\nx = 1\n"] = (
            4, "x", "після 'перехопи*' (рядок 3)"
        )
        for source, (line, marked, after) in cases.items():
            message = f"IndentationError: {after} очікується блок з відступом"
            self.assert_syntax_error(source, line, marked[0], message, column=0)

    def test_wrong_indentation(self):
        self.assert_syntax_error(
            "x = 1\n    якщо x: пропусти\n",
            2,
            "я",
            "IndentationError: зайвий відступ",
            column=4,
        )
        self.assert_syntax_error(
            "якщо правда:\n        x = 1\n    якщо x: пропусти\n",
            3,
            "я",
            "IndentationError: відступ не збігається з жодним із зовнішніх рівнів",
            column=4,
        )
        self.assert_syntax_error(
            "якщо правда:\n\tx = 1\n        якщо x: пропусти\n",
            3,
            "я",
            "TabError: у відступах змішано табуляції та пробіли",
            column=8,
        )

    def test_invalid_syntax(self):
        self.assert_syntax_error(
            f"{PREFIX}x = 1 2\n", 1, "2", "SyntaxError: неправильний синтаксис"
        )

    def test_end_of_file_inside_a_statement(self):
        self.assert_syntax_error(
            f"{PREFIX}x = \\", 1, " ", "SyntaxError: файл закінчився посеред інструкції",
            column=len(PREFIX) + 5,
        )

    def test_compiler_errors_keep_their_message(self):
        self.assert_syntax_error(
            f"{PREFIX}поверни 'є'\n", 1, "поверни 'є'", "SyntaxError: 'return' outside function"
        )

    def test_raised_without_a_location(self):
        result = udav(self.write("програма.udav", "кинь SyntaxError('моє')\n"))
        self.assertEqual(result.stderr.splitlines()[-1], "SyntaxError: моє")


if __name__ == "__main__":
    unittest.main()

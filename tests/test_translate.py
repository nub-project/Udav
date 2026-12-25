import keyword
import unittest

from udav.translate import translate
from udav.words import KEYWORDS, SOFT_KEYWORDS

SPEC_KEYWORDS = """
if:якщо elif:а_якщо else:інакше for:для in:серед while:поки break:перерви continue:далі
pass:пропусти True:правда False:неправда None:нічого and:та or:або not:не is:це
import:підключи from:із def:функція return:поверни lambda:лямбда class:клас yield:видай
global:глобально nonlocal:зовнішня async:асинхронна await:дочекайся try:спробуй
except:перехопи finally:наприкінці raise:кинь assert:переконайся del:видали with:маючи as:як
"""


class TranslateTest(unittest.TestCase):
    def assert_translates(self, udav, python):
        self.assertEqual(translate(udav), python)

    def assert_unchanged(self, source):
        self.assert_translates(source, source)

    def test_every_keyword(self):
        pairs = [pair.split(":") for pair in SPEC_KEYWORDS.split()]
        self.assertEqual({english for english, _ in pairs}, set(keyword.kwlist))
        self.assertEqual(KEYWORDS, {udav: english for english, udav in pairs})
        for english, udav in pairs:
            with self.subTest(udav):
                self.assert_translates(f"x {udav} y\n", f"x {english} y\n")

    def test_every_soft_keyword(self):
        self.assertEqual(SOFT_KEYWORDS, {"обери": "match", "випадок": "case"})
        self.assert_translates(
            "обери x:\n    випадок 1:\n        пропусти\n",
            "match x:\n    case 1:\n        pass\n",
        )

    def test_match_runs(self):
        source = (
            "обери (\n"
            "    значення\n"
            "):  # коментар\n"
            "    випадок n якщо n > 1:\n"
            "        результат = 'багато'\n"
            "    випадок _:\n"
            "        результат = 'мало'\n"
        )
        for value, expected in ((5, "багато"), (0, "мало")):
            scope = {"значення": value}
            exec(translate(source), scope)
            self.assertEqual(scope["результат"], expected)

    def test_soft_keywords_are_names_elsewhere(self):
        self.assert_unchanged("обери = 1\nвипадок = обери\n")
        self.assert_unchanged("обери(випадок)\nx.випадок = 2\n")
        self.assert_unchanged("x = {\n    випадок: 1\n}\n")
        self.assert_unchanged("обери: int = 5\n")
        self.assert_translates("якщо обери:\n    пропусти\n", "if обери:\n    pass\n")

    def test_f_strings(self):
        cases = [
            ('f"привіт {не a}" та b\n', 'f"привіт {not a}" and b\n'),
            ("f'{a якщо b інакше \"не\"}'\n", "f'{a if b else \"не\"}'\n"),
            ('f"а {f\'б {нічого}\'} в"; видали x\n', 'f"а {f\'б {None}\'} в"; del x\n'),
            ('f"{x:{правда}} не {{не}} {не y!r:>5}"\n', 'f"{x:{True}} не {{не}} {not y!r:>5}"\n'),
            ('f"{{}}" або f"{{ї}} {не a}" та b\n', 'f"{{}}" or f"{{ї}} {not a}" and b\n'),
            ('x = f"""не\n{не a} та {\n  b або c}\n""" або d\n',
             'x = f"""не\n{not a} та {\n  b or c}\n""" or d\n'),
        ]
        for udav, python in cases:
            with self.subTest(udav):
                self.assert_translates(udav, python)

    def test_code_after_f_string(self):
        self.assert_translates(
            'друкуй(f"{x}")\nякщо правда:\n    пропусти\n',
            'друкуй(f"{x}")\nif True:\n    pass\n',
        )

    def test_comments_and_strings_are_unchanged(self):
        self.assert_unchanged('# якщо не правда\nx = "для серед" + \'\'\'\nпоки\n\'\'\'\n')

    def test_words_inside_longer_names(self):
        self.assert_unchanged("до_кінця = не_те + якщо_ні\n")

    def test_builtins_and_english_keywords_are_unchanged(self):
        self.assert_unchanged("друкуй(x.рядок, f(рядок=1), довжина(список))\n")
        self.assert_unchanged("if True:\n    print(своє)\n")

    def test_relative_import(self):
        self.assert_translates("із . підключи x\n", "from . import x\n")
        self.assert_translates("із ..a підключи x як y\n", "from ..a import x as y\n")
        self.assert_translates("із ... підключи x\n", "from ... import x\n")

    def test_line_numbers_are_kept(self):
        self.assert_translates("", "")
        self.assert_translates("\n\nякщо a та \\\n   b:\n\n    пропусти", "\n\nif a and \\\n   b:\n\n    pass")
        self.assert_translates("x = не a\r\ny = не b\r\n", "x = not a\r\ny = not b\r\n")
        self.assert_translates("\x0c\nx = не a  # \u2028 не\n", "\x0c\nx = not a  # \u2028 не\n")


if __name__ == "__main__":
    unittest.main()

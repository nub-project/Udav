import ast
import sysconfig
import textwrap
import unittest
from pathlib import Path

from udav.formatter import Options, format_source
from udav.translate import compile_source, parse

ROOT = Path(__file__).resolve().parent.parent
RUN = ROOT / "test" / "run"


class FormatterTest(unittest.TestCase):
    def check(self, source, expected, options=None):
        source, expected = textwrap.dedent(source), textwrap.dedent(expected)
        options = options or Options()
        compile_source(source, "x.udav")
        self.assertEqual(format_source(source, options), expected)
        self.assertEqual(format_source(expected, options), expected)
        self.assertEqual(self.tree(source), self.tree(expected))

    def tree(self, source, name="x.udav"):
        return ast.dump(parse(source, name))


class StyleTest(FormatterTest):
    def test_spaces(self):
        self.check(
            """\
            x=1+2*3 **2
            y = - x+( ~x )- -1
            друкуй ( x,y , sep = "" ) ;друкуй(x [ 0 ] . real)
            z = не ( x ) та - 1<2
            w=(n :=10)
            v = 1 .real
            """,
            """\
            x = 1 + 2 * 3 ** 2
            y = -x + (~x) - -1
            друкуй(x, y, sep=""); друкуй(x[0].real)
            z = не (x) та -1 < 2
            w = (n := 10)
            v = 1 .real
            """,
        )

    def test_functions_and_calls(self):
        self.check(
            """\
            @  оздоба ( a = 1 )
            функція f ( a,b : ціле=1,/,* , c = - 1, ** kw )->  нічого :
              поверни f ( * a, ** kw )
            g = лямбда q = 2 , * r :q
            перший , * решта = x
            """,
            """\
            @оздоба(a=1)
            функція f(a, b: ціле = 1, /, *, c=-1, **kw) -> нічого:
                поверни f(*a, **kw)
            g = лямбда q=2, *r: q
            перший, *решта = x
            """,
        )

    def test_colons(self):
        self.check(
            """\
            a = x [ 1 : 2 , : : - 1 ]
            b = x[i , :]
            c = { 'a' :[лямбда : 0] , 'b' : x[ : n] }
            d : список [ ціле ]=[ ]
            """,
            """\
            a = x[1:2, ::-1]
            b = x[i, :]
            c = {'a': [лямбда: 0], 'b': x[:n]}
            d: список[ціле] = []
            """,
        )

    def test_imports_and_keywords(self):
        self.check(
            """\
            із . підключи x
            із ..a  підключи ( b ,c )
            із ... підключи *
            спробуй: пропусти
            перехопи * E як e: пропусти
            """,
            """\
            із . підключи x
            із ..a підключи (b, c)
            із ... підключи *
            спробуй: пропусти
            перехопи* E як e: пропусти
            """,
        )

    def test_soft_keywords(self):
        self.check(
            """\
            обери  ( x ) :
              випадок - 1 :
                пропусти
              випадок [ * _ ] :
                match ( x ) :
                  case - 1 : пропусти
            обери(x)
            """,
            """\
            обери (x):
                випадок -1:
                    пропусти
                випадок [*_]:
                    match (x):
                        case -1: пропусти
            обери(x)
            """,
        )

    def test_blank_lines(self):
        self.check(
            "\n\nx = 1\n \t\n\n\n\ny = 2\n\nz = 3\n\n\n",
            "x = 1\n\n\ny = 2\n\nz = 3\n",
        )

    def test_empty(self):
        self.check("\n\n", "")

    def test_test_blocks(self):
        source = 'тест  "додає" :\n  переконайся 1+1==2\n'
        expected = 'тест "додає":\n    переконайся 1 + 1 == 2\n'
        self.assertEqual(format_source(source, Options()), expected)
        self.assertEqual(
            self.tree(source, "x.test.udav"), self.tree(expected, "x.test.udav")
        )


class CommentTest(FormatterTest):
    def test_comments_keep_their_block(self):
        self.check(
            """\
              # перший
            якщо x:# після двокрапки
                    # перед тілом
              y=1    # після коду
                  # наприкінці тіла
             # перед інакше
            інакше:
              пропусти
              # останній
            """,
            """\
            # перший
            якщо x:  # після двокрапки
                # перед тілом
                y = 1  # після коду
                # наприкінці тіла
            # перед інакше
            інакше:
                пропусти
                # останній
            """,
        )

    def test_comment_after_nested_blocks(self):
        self.check(
            """\
            для a серед b:
              для c серед a:
                пропусти
                # внутрішній
              # зовнішній
            x = 1
            """,
            """\
            для a серед b:
                для c серед a:
                    пропусти
                    # внутрішній
                # зовнішній
            x = 1
            """,
        )


class BracketTest(FormatterTest):
    def test_lines_stay_and_are_indented(self):
        self.check(
            """\
            функція f():
              x = [
              1,
                    # коментар
              [2,
              3],
                # ще
                  ]
              друкуй(x, {
              'a': 1
              })
              y = [i
              для i серед x
              якщо i
              ]
            """,
            """\
            функція f():
                x = [
                    1,
                    # коментар
                    [2,
                        3],
                    # ще
                ]
                друкуй(x, {
                    'a': 1
                })
                y = [i
                    для i серед x
                    якщо i
                ]
            """,
        )

    def test_backslash(self):
        self.check(
            """\
            якщо x:
              y = 1+\\
            2 + \\
                (3
            )
            """,
            """\
            якщо x:
                y = 1 + \\
                    2 + \\
                    (3
                    )
            """,
        )


class StringTest(FormatterTest):
    def test_multiline_strings_are_not_touched(self):
        self.check(
            'якщо x:\n  s = """перший  \n другий=1  \n"""  +x\n',
            'якщо x:\n    s = """перший  \n другий=1  \n""" + x\n',
        )

    def test_f_strings_are_not_touched(self):
        self.check(
            """\
            a=f"{ x = }  {y!r:>{ 1 }} {{ }}"+f'{ не x }'
            b = f\"\"\"
              { x +1 }
            \"\"\"  .strip( )
            """,
            """\
            a = f"{ x = }  {y!r:>{ 1 }} {{ }}" + f'{ не x }'
            b = f\"\"\"
              { x +1 }
            \"\"\".strip()
            """,
        )


class PreservationTest(FormatterTest):
    def test_programs(self):
        # English keywords work in Udav, so Python's own modules are Udav programs too.
        library = Path(sysconfig.get_path("stdlib"))
        modules = ["argparse.py", "dataclasses.py", "textwrap.py", "tokenize.py"]
        programs = [*RUN.glob("*.udav"), *(library / name for name in modules)]
        for program in programs:
            with self.subTest(program.name):
                source = program.read_text(encoding="utf-8")
                result = format_source(source, Options())
                self.assertEqual(self.tree(result), self.tree(source))
                self.assertEqual(format_source(result, Options()), result)


if __name__ == "__main__":
    unittest.main()

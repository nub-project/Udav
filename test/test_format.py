import ast
import os
import subprocess
import sys
import sysconfig
import tempfile
import textwrap
import unittest
from pathlib import Path

from udav.editorconfig import options_for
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

    def test_type_parameters(self):
        self.check(
            """\
            функція f[ T : ціле ](x) : поверни x[1 : 2]
            клас A[ T : ціле ] : пропусти
            type X[ T : ціле ]=список[ T ]
            """,
            """\
            функція f[T: ціле](x): поверни x[1:2]
            клас A[T: ціле]: пропусти
            type X[T: ціле] = список[T]
            """,
        )

    def test_type_parameter_defaults(self):
        source = "клас A[ T : ціле=ціле ] : пропусти\n"
        if sys.version_info >= (3, 13):
            self.check(source, "клас A[T: ціле = ціле]: пропусти\n")
        else:
            with self.assertRaises(SyntaxError):
                compile_source(source, "x.udav")

    def test_names_and_numbers(self):
        self.check(
            """\
            match(a, {"k" :1})
            match[1 : 2]=x
            y = 1.5 .hex( )+1 .real
            """,
            """\
            match(a, {"k": 1})
            match[1:2] = x
            y = 1.5.hex() + 1 .real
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


class EditorConfigTest(unittest.TestCase):
    SOURCE = "якщо x:\n  y  # c  \n"

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)

    def config(self, text, folder="."):
        path = self.directory / folder / ".editorconfig"
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def formatted(self, path="a.udav"):
        return format_source(self.SOURCE, options_for(self.directory / path))

    def keys(self, *lines):
        self.config("\n".join(["root = true", "[*]", *lines]))
        return self.formatted()

    def test_defaults(self):
        self.assertEqual(self.keys(), "якщо x:\n    y  # c\n")

    def test_every_key(self):
        cases = [
            (["indent_style = tab"], "якщо x:\n\ty  # c\n"),
            (["indent_style = space", "indent_size = 2"], "якщо x:\n  y  # c\n"),
            (["indent_size = tab", "tab_width = 3"], "якщо x:\n   y  # c\n"),
            (["tab_width = 3"], "якщо x:\n    y  # c\n"),
            (["end_of_line = crlf"], "якщо x:\r\n    y  # c\r\n"),
            (["insert_final_newline = false"], "якщо x:\n    y  # c"),
            (["trim_trailing_whitespace = false"], "якщо x:\n    y  # c  \n"),
            (["Indent_Size = TAB", "TAB_WIDTH = 1"], "якщо x:\n y  # c\n"),
        ]
        for lines, expected in cases:
            with self.subTest(lines):
                self.assertEqual(self.keys(*lines), expected)

    def test_sections(self):
        for section, size in [
            ("*", 2),
            ("**", 2),
            ("*.udav", 2),
            ("*.{py, udav}", 2),
            ("*.py", 4),
            ("a.udav", 4),
        ]:
            with self.subTest(section):
                self.config(f"root = true\n[{section}]\nindent_size = 2\n")
                self.assertEqual(self.formatted(), f"якщо x:\n{' ' * size}y  # c\n")

    def test_nearer_files_win_and_root_stops(self):
        self.config("root = true\n[*]\nindent_size = 8\n")
        self.config("[*]\nindent_size = 2\nend_of_line = crlf\n", "a")
        self.config("; c\n[*]\nindent_size = 1\nend_of_line = cr\n", "a/b")
        self.assertEqual(self.formatted("a/b/c.udav"), "якщо x:\r\n y  # c\r\n")
        self.config("root = true\n", "a/b")
        self.assertEqual(self.formatted("a/b/c.udav"), "якщо x:\n    y  # c\n")


class CommandTest(unittest.TestCase):
    MESSY, CLEAN = "x=1\n".encode(), "x = 1\n".encode()

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.write(".editorconfig", b"root = true\n")

    def write(self, name, data):
        path = self.directory / name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(data)
        return path

    def udav(self, *args, stdin=b""):
        return subprocess.run(
            [sys.executable, "-m", "udav", "format", *args],
            input=stdin,
            capture_output=True,
            cwd=self.directory,
            env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
            timeout=30,
        )

    def test_rewrites_udav_files_of_folders(self):
        first = self.write("a.udav", self.MESSY)
        second = self.write("вкладена/б.test.udav", 'тест  "а":\n переконайся  1\n'.encode())
        other = self.write("c.py", self.MESSY)
        result = self.udav()
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, b"", b""))
        self.assertEqual(first.read_bytes(), self.CLEAN)
        self.assertEqual(second.read_bytes(), 'тест "а":\n    переконайся 1\n'.encode())
        self.assertEqual(other.read_bytes(), self.MESSY)

    def test_check(self):
        messy = self.write("a.udav", self.MESSY)
        self.write("b.udav", self.CLEAN)
        result = self.udav("--check", "a.udav", "b.udav")
        self.assertEqual((result.returncode, result.stdout.split()), (1, [b"a.udav"]))
        self.assertEqual(messy.read_bytes(), self.MESSY)
        self.assertEqual(self.udav("--check", "b.udav").returncode, 0)

    def test_stdout_and_stdin(self):
        path = self.write("a.udav", self.MESSY)
        self.assertEqual(self.udav("--stdout", "a.udav").stdout, self.CLEAN)
        self.assertEqual(path.read_bytes(), self.MESSY)
        self.write(".editorconfig", b"root = true\n[*.udav]\nend_of_line = crlf\n")
        self.assertEqual(self.udav("-", stdin=self.MESSY).stdout, b"x = 1\r\n")

    def test_line_endings_and_bom(self):
        path = self.write("a.udav", b"\xef\xbb\xbfx = 1\r\ny = 2\r")
        self.assertEqual(self.udav("--check", "a.udav").returncode, 1)
        self.assertEqual(self.udav("a.udav").returncode, 0)
        self.assertEqual(path.read_bytes(), b"\xef\xbb\xbfx = 1\ny = 2\n")

    def test_broken_files_are_left_alone(self):
        broken = self.write("a.udav", "x=(\n".encode())
        binary = self.write("b.udav", b"x='\xff'\n")
        good = self.write("c.udav", self.MESSY)
        result = self.udav()
        self.assertEqual(result.returncode, 1)
        self.assertIn("SyntaxError", result.stderr.decode())
        self.assertIn("UTF-8", result.stderr.decode())
        self.assertEqual(broken.read_bytes(), b"x=(\n")
        self.assertEqual(binary.read_bytes(), b"x='\xff'\n")
        self.assertEqual(good.read_bytes(), self.CLEAN)

    def test_wrong_calls(self):
        for args in [
            ["--wrong"],
            ["absent.udav"],
            ["--check", "--stdout", "a.udav"],
            ["-", "a.udav"],
            ["--stdout"],
        ]:
            with self.subTest(args):
                self.assertEqual(self.udav(*args).returncode, 2)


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

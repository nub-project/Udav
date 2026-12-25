import os
import sys
import tokenize
import types

from udav import __version__
from udav.errors import report
from udav.importer import add_builtin_aliases, compile_file

HELP = """\
Використання:
  udav програма.udav [аргументи...]   запустити
  udav --check програма.udav          перевірити синтаксис, не запускати
  udav --version                      показати версію
  udav --help                         показати цю довідку
"""


def main(args):
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")

    match args:
        case ["--help"]:
            print(HELP, end="")
        case ["--version"]:
            print(f"udav {__version__}")
        case ["--check", path]:
            return 0 if _compile_file(path) else 1
        case [path, *rest] if not path.startswith("-"):
            code = _compile_file(path)
            if code is None:
                return 1
            _run(code, path, rest)
        case _:
            print("udav: неправильний виклик; спробуйте udav --help", file=sys.stderr)
            return 2
    return 0


def _compile_file(path):
    """Return the code object of a .udav file, or None after reporting why not."""
    try:
        return compile_file(os.path.abspath(path))
    except OSError:
        error = f"не вдалося відкрити файл: {path}"
    except UnicodeDecodeError:
        error = f"{path}: файл не в кодуванні UTF-8"
    except SyntaxError as exception:
        error = f"{path}:{exception.lineno}: синтаксична помилка: {exception.msg}"
    except tokenize.TokenError as exception:
        message, (line, _) = exception.args
        error = f"{path}:{line}: синтаксична помилка: {message}"
    print(f"udav: {error}", file=sys.stderr)
    return None


def _run(code, path, args):
    module = types.ModuleType("__main__")
    module.__file__ = code.co_filename
    add_builtin_aliases(module.__dict__)
    sys.modules["__main__"] = module
    sys.argv = [path, *args]
    sys.path[0] = os.path.dirname(code.co_filename)
    sys.excepthook = report
    exec(code, module.__dict__)

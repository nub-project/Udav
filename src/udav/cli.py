import os
import sys

from udav import __version__
from udav.errors import report
from udav.importer import compile_file, main_module
from udav.runner import find_test_files, run_test, run_tests
from udav.testing import TEST_SUFFIX

HELP = """\
Використання:
  udav програма.udav [аргументи...]   запустити
  udav --check програма.udav          перевірити синтаксис, не запускати
  udav test [шляхи] [--filter текст]  запустити тести з файлів *.test.udav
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
        case ["test", *rest]:
            return _test(rest)
        # How run_tests starts the process of one test.
        case ["--run-test", path, name]:
            return run_test(path, name)
        case [path, *_] if path.endswith(TEST_SUFFIX):
            return _usage_error(f"{path} є тестовим файлом, запустіть його так: udav test {path}")
        case [path, *rest] if not path.startswith("-"):
            code = _compile_file(path)
            if code is None:
                return 1
            _run(code, path, rest)
        case _:
            return _usage_error("неправильний виклик")
    return 0


def _usage_error(reason):
    print(f"udav: {reason}; спробуйте udav --help", file=sys.stderr)
    return 2


def _test(args):
    paths, text = [], ""
    rest = iter(args)
    for arg in rest:
        if arg == "--help":
            print(HELP, end="")
            return 0
        if arg == "--filter":
            text = next(rest, None)
            if text is None:
                return _usage_error("після --filter потрібен текст")
        elif arg.startswith("-"):
            return _usage_error(f"невідомий параметр {arg}")
        else:
            paths.append(arg)
    try:
        files = find_test_files(paths or ["."])
    except ValueError as error:
        return _usage_error(str(error))
    return run_tests(files, text)


def _compile_file(path):
    """Return the code object of a .udav file, or None after reporting why not."""
    try:
        return compile_file(os.path.abspath(path))
    except OSError:
        error = f"не вдалося відкрити файл: {path}"
    except UnicodeDecodeError:
        error = f"{path}: файл не в кодуванні UTF-8"
    except SyntaxError as exception:
        report(type(exception), exception, None)
        return None
    print(f"udav: {error}", file=sys.stderr)
    return None


def _run(code, path, args):
    module = main_module(path, args)
    sys.excepthook = report
    exec(code, module.__dict__)

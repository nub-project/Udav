import ast
import codecs
import os
import sys

from udav import __version__
from udav.convert import ConversionError, python_to_udav, udav_to_python
from udav.editorconfig import options_for
from udav.errors import report
from udav.formatter import format_source
from udav.importer import compile_file, main_module
from udav.processes import install, use_utf8
from udav.runner import find_test_files, run_test, run_tests
from udav.testing import TEST_SUFFIX
from udav.translate import compile_source

HELP = """\
Використання:
  udav програма.udav [аргументи...]   запустити
  udav --check програма.udav          перевірити синтаксис, не запускати
  udav вхід.udav -o вихід.py          перекласти в Python
  udav вхід.py -o вихід.udav          перекласти в Udav
  udav format [шляхи]                 відформатувати файли .udav
      --check                         лише перелічити ті, що зміняться
      --stdout                        надрукувати результат для одного файлу
      -                               зі стандартного вводу в стандартний вивід
  udav test [шляхи] [--filter текст]  запустити тести з файлів *.test.udav
  udav lsp                            мовний сервер для редактора (LSP)
  udav --version                      показати версію
  udav --help                         показати цю довідку
"""


def main(args=None):
    if args is None:
        args = sys.argv[1:]
    use_utf8()

    match args:
        case ["--help"]:
            print(HELP, end="")
        case ["--version"]:
            print(f"udav {__version__}")
        case ["--check", path]:
            return 0 if _compile_file(path) else 1
        case [source, "-o", target] if _convertible(source, target):
            return _convert(source, target)
        case [source, "-o", _] if source.endswith(".py"):
            return _usage_error(f"{source} можна перекласти лише у файл .udav")
        case ["lsp"]:
            # Not at the top: its imports would slow every program and shadow the user's modules.
            from udav.lsp import serve

            return serve()
        case ["format", *rest]:
            return _format(rest)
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


def _format(args):
    if "--help" in args:
        print(HELP, end="")
        return 0
    check, to_stdout = "--check" in args, "--stdout" in args
    paths = [arg for arg in args if arg not in ("--check", "--stdout")]
    unknown = next((arg for arg in paths if arg != "-" and arg.startswith("-")), None)
    if unknown:
        return _usage_error(f"невідомий параметр {unknown}")
    paths = paths or ["."]
    if check and to_stdout:
        return _usage_error("--check і --stdout не можна вживати разом")
    if "-" in paths and len(paths) > 1:
        return _usage_error("- не можна вживати разом з іншими шляхами")
    if to_stdout and (len(paths) > 1 or os.path.isdir(paths[0])):
        return _usage_error("для --stdout потрібен рівно один файл")
    missing = next((path for path in paths if path != "-" and not os.path.exists(path)), None)
    if missing:
        return _usage_error(f"немає такого файлу чи теки: {missing}")

    failed = False
    for path in _source_files(paths):
        # Bytes, because text mode would change the line endings.
        try:
            if path == "-":
                data = sys.stdin.buffer.read()
            else:
                with open(path, "rb") as file:
                    data = file.read()
        except OSError:
            print(f"udav: не вдалося відкрити файл: {path}", file=sys.stderr)
            failed = True
            continue
        result = _formatted(data, path)
        if result is None:
            failed = True
        elif check:
            if result != data:
                print(path)
                failed = True
        elif to_stdout or path == "-":
            sys.stdout.buffer.write(result)
        elif result != data:
            try:
                with open(path, "wb") as file:
                    file.write(result)
            except OSError:
                print(f"udav: не вдалося записати файл: {path}", file=sys.stderr)
                failed = True
    return 1 if failed else 0


def _source_files(paths):
    for path in paths:
        if not os.path.isdir(path):
            yield path
            continue
        found = (
            os.path.join(folder, name)
            for folder, _, names in os.walk(path)
            for name in names
            if name.endswith(".udav")
        )
        # A link may lead out of the folder.
        yield from sorted(file for file in found if not os.path.islink(file))


def _formatted(data, path):
    """Return the formatted bytes of a file, or None after reporting why not."""
    standard_input = path == "-"
    try:
        source = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        print(f"udav: {path}: файл не в кодуванні UTF-8", file=sys.stderr)
        return None
    source = source.replace("\r\n", "\n").replace("\r", "\n")
    try:
        compile_source(source, "<stdin>" if standard_input else os.path.abspath(path))
    except SyntaxError as error:
        report(type(error), error, None)
        return None
    # Standard input is styled as a file of the current folder would be.
    options = options_for("stdin.udav" if standard_input else path)
    bom = codecs.BOM_UTF8 if data.startswith(codecs.BOM_UTF8) else b""
    return bom + format_source(source, options).encode()


def _convertible(source, target):
    pairs = (".udav", ".py"), (".py", ".udav")
    return any(source.endswith(left) and target.endswith(right) for left, right in pairs)


def _convert(source, target):
    if source.endswith(TEST_SUFFIX):
        return _usage_error(f"{source} є тестовим файлом, у Python його не перекласти")
    try:
        with open(source, "rb") as file:
            data = file.read()
        text = data.decode("utf-8-sig")
    except OSError:
        print(f"udav: не вдалося відкрити файл: {source}", file=sys.stderr)
        return 1
    except UnicodeDecodeError:
        print(f"udav: {source}: файл не в кодуванні UTF-8", file=sys.stderr)
        return 1
    newline = "\r\n" if "\r\n" in text else "\n"
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    try:
        if source.endswith(".udav"):
            compile_source(text, os.path.abspath(source))
            result = udav_to_python(text)
        else:
            compile(text, os.path.abspath(source), "exec", ast.PyCF_ONLY_AST, dont_inherit=True)
            result = python_to_udav(text)
    except SyntaxError as error:
        report(type(error), error, None)
        return 1
    except ConversionError as error:
        print(f"udav: {source}: {error}", file=sys.stderr)
        return 1
    bom = codecs.BOM_UTF8 if data.startswith(codecs.BOM_UTF8) else b""
    try:
        with open(target, "wb") as file:
            file.write(bom + result.replace("\n", newline).encode())
    except OSError:
        print(f"udav: не вдалося записати файл: {target}", file=sys.stderr)
        return 1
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
        report(type(exception), exception, None)
        return None
    print(f"udav: {error}", file=sys.stderr)
    return None


def _run(code, path, args):
    install()
    module = main_module(path, args)
    sys.excepthook = report
    exec(code, module.__dict__)

"""udav test: every test block runs in a process of its own."""

import os
import subprocess
import sys
from types import CodeType, GeneratorType

from udav.errors import describe, report
from udav.importer import compile_file, main_module
from udav.processes import install
from udav.testing import TEST_PREFIX, TEST_SUFFIX

# Exit codes of a test's process. Any other one means that the test ended it, as os._exit does.
_PASSED, _FAILED = 10, 11

_CHILD = (
    "import sys; sys.path.insert(0, sys.argv.pop(1)); "
    "from udav.cli import main; sys.exit(main(sys.argv[1:]))"
)


def find_test_files(paths):
    """Return the test files among the paths, searching folders recursively."""
    files = []
    for path in paths:
        if os.path.isdir(path):
            files += sorted(
                os.path.join(folder, name)
                for folder, _, names in os.walk(path)
                for name in names
                if name.endswith(TEST_SUFFIX)
            )
        elif not os.path.exists(path):
            raise ValueError(f"немає такого файлу чи теки: {path}")
        elif not path.endswith(TEST_SUFFIX):
            raise ValueError(f"{path} не є тестовим файлом (*{TEST_SUFFIX})")
        else:
            files.append(path)
    return files


def run_tests(files, text):
    """Run the tests whose name contains the text; return the exit code."""
    passed = failed = 0
    for path in files:
        names = _test_names(path)
        if names is None:
            failed += 1
            continue
        for name in names:
            if text not in name:
                continue
            code = _start_test(path, name)
            if code == _PASSED:
                print(f"PASS {name}")
                passed += 1
                continue
            if code != _FAILED:
                print(f"FAIL {name}: програма завершилася до кінця тесту (код {code})")
            failed += 1
    print(f"{passed} пройдено, {failed} провалено")
    return 1 if failed else 0


def _test_names(path):
    """Return the names of a file's tests, or None after reporting why it has none."""
    try:
        code = compile_file(os.path.abspath(path))
    except OSError:
        reason = "не вдалося відкрити файл"
    except UnicodeDecodeError:
        reason = "файл не в кодуванні UTF-8"
    except SyntaxError as error:
        report(type(error), error, None)
        reason = "файл не компілюється"
    else:
        return [
            constant.co_name.removeprefix(TEST_PREFIX)
            for constant in code.co_consts
            if isinstance(constant, CodeType) and constant.co_name.startswith(TEST_PREFIX)
        ]
    print(f"FAIL {path}: {reason}")
    return None


def _start_test(path, name):
    sys.stdout.flush()
    sys.stderr.flush()
    package_root = os.path.dirname(os.path.dirname(__file__))
    # -P keeps files of the current folder from shadowing the modules Udav itself needs.
    command = [sys.executable, "-P", "-c", _CHILD, package_root, "--run-test", path, name]
    return subprocess.run(command).returncode


def run_test(path, name):
    """Run one test in this process and return its exit code."""
    # The test may change both of these.
    output, full_path = sys.stdout, os.path.abspath(path)
    try:
        code = compile_file(full_path)
        install()
        namespace = main_module(path, []).__dict__
        exec(code, namespace)
        # Calling a generator runs nothing, so it must not count as passed.
        if not isinstance(namespace[TEST_PREFIX + name](), GeneratorType):
            return _PASSED
        reason = "у тесті не можна вживати видай"
    except KeyboardInterrupt:
        raise
    except BaseException as exception:
        reason = _reason(exception, full_path)
    print(f"FAIL {name}: {reason}", file=output, flush=True)
    return _FAILED


def _reason(exception, path):
    message, frame = describe(exception)
    if isinstance(exception, AssertionError):
        message = str(exception) or "твердження хибне"
    elif isinstance(exception, SystemExit):
        message = f"тест завершив програму з кодом {exception.code!r}"
    if frame is None:
        return message
    file = "" if frame.filename == path else f"{os.path.basename(frame.filename)}, "
    return f"{file}рядок {frame.lineno}: {message}"

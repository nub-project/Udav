"""Make the processes that multiprocessing starts run Udav programs."""

import os
import sys
import types
from multiprocessing import spawn

from udav.importer import add_builtin_aliases, compile_file

_PACKAGE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_get_command_line = spawn.get_command_line


def install():
    spawn.get_command_line = _command_line
    spawn._fixup_main_from_path = _run_main


def use_utf8():
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")


def _command_line(**kwds):
    command = _get_command_line(**kwds)
    # The child gets the program's sys.path only later, and Udav need not be on it. The root is
    # an argument because Windows joins the command without escaping the quotes in it.
    code = command.index("-c") + 1
    command[code] = (
        "import sys; sys.path.insert(0, sys.argv[2]); "
        "from udav.processes import install; install(); " + command[code]
    )
    return [*command, _PACKAGE_ROOT]


def _run_main(path):
    use_utf8()
    module = types.ModuleType("__mp_main__")
    module.__file__ = path
    add_builtin_aliases(module.__dict__)
    sys.modules["__main__"] = sys.modules["__mp_main__"] = module
    exec(compile_file(path), module.__dict__)

import builtins
import sys
from importlib.machinery import (
    BYTECODE_SUFFIXES,
    EXTENSION_SUFFIXES,
    SOURCE_SUFFIXES,
    ExtensionFileLoader,
    FileFinder,
    SourceFileLoader,
    SourcelessFileLoader,
)

from udav.translate import translate
from udav.words import BUILTINS


def compile_file(path):
    with open(path, encoding="utf-8-sig") as file:
        source = file.read()
    return compile(translate(source), path, "exec", dont_inherit=True)


def add_builtin_aliases(namespace):
    for name, original in BUILTINS.items():
        namespace[name] = getattr(builtins, original)


class _UdavLoader(SourceFileLoader):
    # The inherited get_code would read and write the .pyc that belongs to a namesake .py.
    def get_code(self, fullname):
        return compile_file(self.get_filename(fullname))

    def exec_module(self, module):
        add_builtin_aliases(module.__dict__)
        super().exec_module(module)


def install():
    # One finder for all suffixes: a separate one would lose __init__.udav packages to
    # namespace packages. The order makes .py win over .udav.
    hook = FileFinder.path_hook(
        (ExtensionFileLoader, EXTENSION_SUFFIXES),
        (SourceFileLoader, SOURCE_SUFFIXES),
        (SourcelessFileLoader, BYTECODE_SUFFIXES),
        (_UdavLoader, [".udav"]),
    )
    sys.path_hooks.insert(0, hook)
    sys.path_importer_cache.clear()

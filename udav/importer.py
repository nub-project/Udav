import builtins

from udav.translate import translate
from udav.words import BUILTINS


def compile_file(path):
    with open(path, encoding="utf-8-sig") as file:
        source = file.read()
    return compile(translate(source), path, "exec", dont_inherit=True)


def add_builtin_aliases(namespace):
    for name, original in BUILTINS.items():
        namespace[name] = getattr(builtins, original)

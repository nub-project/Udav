"""Rewrite a Udav file as Python and back, changing words and names only."""

import ast

from udav.translate import find_replacements, translate
from udav.words import BUILTINS, KEYWORDS, SOFT_KEYWORDS

_PYTHON_BUILTINS = {original: word for word, original in BUILTINS.items()}
_PYTHON_KEYWORDS = {original: word for word, original in KEYWORDS.items()}
_PYTHON_SOFT_KEYWORDS = {original: word for word, original in SOFT_KEYWORDS.items()}
_SELF, _UKRAINIAN_SELF = "self", "своє"
_RESERVED = {*KEYWORDS, *SOFT_KEYWORDS, *BUILTINS, _UKRAINIAN_SELF}


class ConversionError(Exception):
    """Why a file has no faithful translation, in Ukrainian."""


def udav_to_python(source: str) -> str:
    """Translate a Udav program that compiles; its lines must end with "\\n"."""
    python = translate(source)
    names = _Names(ast.parse(python))
    renames, clashes = {}, {}
    for node, scope in names.builtin_loads(BUILTINS):
        original = BUILTINS[node.id]
        if names.is_builtin(original, scope, node):
            renames[node.lineno, node.col_offset] = node.id, original
        else:
            clashes.setdefault(f"{node.id} → {original}", set()).add(node.lineno)
    if clashes:
        raise _refusal("у Python ці назви тут означають не вбудовані функції", clashes)
    return _rename(python, renames | names.renames(_UKRAINIAN_SELF, _SELF))


def python_to_udav(source: str) -> str:
    """Translate a Python program that parses; its lines must end with "\\n"."""
    names = _Names(ast.parse(source))
    taken = {}
    # No keyword is an identifier here, so only Udav words can match.
    for token, _ in find_replacements(source, False, dict.fromkeys(_RESERVED, ""), {})[0]:
        taken.setdefault(token.string, set()).add(token.start[0])
    if taken:
        raise _refusal("у файлі є назви, що є словами Udav", taken)

    renames = names.renames(_SELF, _UKRAINIAN_SELF)
    # A star import may replace any builtin.
    if "*" not in names.other:
        for node, _ in names.builtin_loads(_PYTHON_BUILTINS):
            renames[node.lineno, node.col_offset] = node.id, _PYTHON_BUILTINS[node.id]
    renamed = _rename(source, renames)

    lines = renamed.split("\n")
    words = find_replacements(renamed, False, _PYTHON_KEYWORDS, _PYTHON_SOFT_KEYWORDS)[0]
    for token, word in reversed(words):
        row, start = token.start
        line = lines[row - 1]
        # `1if` is valid Python, but `1якщо` is not.
        space = " " if line[:start][-1:].isalnum() or line[:start].endswith(".") else ""
        lines[row - 1] = line[:start] + space + word + line[token.end[1] :]
    return "\n".join(lines)


def _refusal(reason, names):
    listed = (
        f"  {name} (рядки: {', '.join(map(str, sorted(rows)))})" for name, rows in names.items()
    )
    return ConversionError("\n".join([f"{reason}:", *listed]))


def _rename(source, renames):
    """Replace names at AST positions, whose columns count UTF-8 bytes."""
    lines = [line.encode() for line in source.split("\n")]
    for (row, column), (old, new) in sorted(renames.items(), reverse=True):
        line, end = lines[row - 1], column + len(old.encode())
        if line[column:end] == old.encode():
            lines[row - 1] = line[:column] + new.encode() + line[end:]
    return b"\n".join(lines).decode()


class _Scope:
    def __init__(self, kind, parent=None):
        self.kind = kind  # "module", "class", "function" or "comprehension"
        self.parent = parent
        self.bound = {}  # name -> the position from which it is bound
        self.declared = set()  # as global


class _Names(ast.NodeVisitor):
    """Every name of a module with its scope.

    Not symtable: it merges comprehensions into the enclosing function, so it cannot tell
    a loop variable `list` from the builtin used next to it.
    """

    def __init__(self, tree):
        self.module = self.scope = _Scope("module")
        self.uses = []  # (Name or arg, its scope)
        self.other = set()  # names bound or declared in any other way
        self.assigned_at = None  # the end of the statement or expression that binds
        self.visit(tree)

    def builtin_loads(self, words):
        for node, scope in self.uses:
            if (
                isinstance(node, ast.Name)
                and isinstance(node.ctx, ast.Load)
                and node.id in words
                and self.is_builtin(node.id, scope, node)
            ):
                yield node, scope

    def is_builtin(self, name, scope, node):
        position = node.lineno, node.col_offset
        immediate, current = True, scope
        while current.parent and name not in current.declared:
            immediate = immediate and current.kind != "function"
            bound = current.bound.get(name)
            if current.kind == "class":
                # Methods do not see it, and the class body sees it only once it is bound.
                if current is scope and bound and position >= bound:
                    return False
            elif bound:
                return False
            current = current.parent
        bound = self.module.bound.get(name)
        # As in `список = список(x)`: until then the module body still sees the builtin.
        return not bound or (immediate and current is self.module and position < bound)

    def renames(self, old, new):
        """Rename a variable, unless the file has the new name or binds either one oddly."""
        ids = {_id(node) for node, _ in self.uses}
        if new in ids or {old, new} & self.other:
            return {}
        return {
            (node.lineno, node.col_offset): (old, new)
            for node, _ in self.uses
            if _id(node) == old
        }

    def _bind(self, name, node, scope=None):
        scope = scope or self.scope
        if name in scope.declared:
            scope = self.module
        position = self.assigned_at or (node.lineno, node.col_offset)
        scope.bound[name] = min(position, scope.bound.get(name, position))

    def _bind_other(self, name, node):
        if name:
            self.other.add(name)
            self._bind(name, node)

    def _inside(self, kind, nodes):
        outer, self.scope = self.scope, _Scope(kind, self.scope)
        for node in nodes:
            self.visit(node)
        self.scope = outer

    def visit_Name(self, node):
        self.uses.append((node, self.scope))
        if not isinstance(node.ctx, ast.Load):
            self._bind(node.id, node)

    def _assign(self, statement, *targets):
        """Visit targets that are bound only once the statement's values are evaluated."""
        self.assigned_at = statement.end_lineno, statement.end_col_offset
        self._visit_all(targets)
        self.assigned_at = None

    def visit_Assign(self, node):
        self.visit(node.value)
        self._assign(node, *node.targets)

    def visit_AnnAssign(self, node):
        self._visit_all([node.annotation, node.value])
        bare_name = node.value is None and isinstance(node.target, ast.Name)
        # Outside a function `x: int` binds nothing.
        if bare_name and self.scope.kind != "function":
            self.uses.append((node.target, self.scope))
        else:
            self._assign(node, node.target)

    def visit_For(self, node):
        self.visit(node.iter)
        self._assign(node.iter, node.target)
        self._visit_all([*node.body, *node.orelse])

    visit_AsyncFor = visit_For

    def visit_withitem(self, node):
        self.visit(node.context_expr)
        self._assign(node.context_expr, node.optional_vars)

    def visit_NamedExpr(self, node):
        self.visit(node.value)
        scope = self.scope
        while scope.kind == "comprehension":
            scope = scope.parent
        self.uses.append((node.target, scope))
        self.assigned_at = node.end_lineno, node.end_col_offset
        self._bind(node.target.id, node.target, scope)
        self.assigned_at = None

    def _bind_definition(self, node):
        self.assigned_at = node.end_lineno, node.end_col_offset
        self._bind_other(node.name, node)
        self.assigned_at = None

    def visit_FunctionDef(self, node):
        self._bind_definition(node)
        self._visit_all(node.decorator_list)
        self._visit_function(node, node.body, getattr(node, "type_params", []), node.returns)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Lambda(self, node):
        self._visit_function(node, [node.body], [], None)

    def _visit_function(self, node, body, type_params, returns):
        args = node.args
        every = [*args.posonlyargs, *args.args, args.vararg, *args.kwonlyargs, args.kwarg]
        every = [arg for arg in every if arg]
        self._visit_all([*args.defaults, *args.kw_defaults])
        outer = self.scope
        if type_params:
            self.scope = _Scope("function", outer)
            self._visit_all(type_params)
        self._visit_all([*(arg.annotation for arg in every), returns])
        self.scope = _Scope("function", self.scope)
        for arg in every:
            self.uses.append((arg, self.scope))
            self._bind(arg.arg, arg)
        self._visit_all(body)
        self.scope = outer

    def visit_ClassDef(self, node):
        self._bind_definition(node)
        self._visit_all(node.decorator_list)
        outer = self.scope
        if type_params := getattr(node, "type_params", []):
            self.scope = _Scope("function", outer)
            self._visit_all(type_params)
        self._visit_all([*node.bases, *node.keywords])
        self._inside("class", node.body)
        self.scope = outer

    def _visit_all(self, nodes):
        for node in nodes:
            if node:
                self.visit(node)

    def _visit_comprehension(self, node):
        first, *rest = node.generators
        self.visit(first.iter)
        elements = [node.key, node.value] if isinstance(node, ast.DictComp) else [node.elt]
        self._inside("comprehension", [first.target, *first.ifs, *rest, *elements])

    visit_ListComp = visit_SetComp = visit_DictComp = visit_GeneratorExp = _visit_comprehension

    def visit_Global(self, node):
        self.other.update(node.names)
        self.scope.declared.update(node.names)

    def visit_Nonlocal(self, node):
        self.other.update(node.names)

    def visit_Import(self, node):
        for alias in node.names:
            self._bind_other(alias.asname or alias.name.split(".")[0], alias)

    visit_ImportFrom = visit_Import

    def visit_ExceptHandler(self, node):
        self._bind_other(node.name, node)
        self.generic_visit(node)

    def visit_MatchAs(self, node):
        self._bind_other(node.name, node)
        self.generic_visit(node)

    visit_MatchStar = visit_MatchAs

    def visit_MatchMapping(self, node):
        self._bind_other(node.rest, node)
        self.generic_visit(node)

    def visit_TypeVar(self, node):
        self._bind_other(node.name, node)
        self.generic_visit(node)

    visit_ParamSpec = visit_TypeVarTuple = visit_TypeVar


def _id(node):
    return node.arg if isinstance(node, ast.arg) else node.id

"""`udav lsp`: a language server over standard input and output. It never runs the program."""

import ast
import io
import json
import os
import re
import sys
import tokenize
import warnings
from pathlib import Path
from urllib.parse import unquote, urlparse

from udav import __version__
from udav.editorconfig import options_for
from udav.errors import explanation
from udav.formatter import format_source
from udav.testing import TEST_PREFIX, TEST_SUFFIX
from udav.translate import compile_source, find_replacements, parse
from udav.words import BUILTINS, KEYWORDS, SOFT_KEYWORDS, TEST

_SCOPES = (
    ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda,
    ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp,
)
_DEFINITIONS = (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
# SymbolKind of the protocol.
_CLASS, _METHOD, _FUNCTION, _VARIABLE = 5, 6, 12, 13


class _UnknownMethod(Exception):
    pass


class Document:
    def __init__(self, uri, text):
        self.uri = uri
        self.path = _path(uri)
        self.tree = None
        # The lines the tree was read from: its positions mean nothing in later ones.
        self.tree_lines = []
        self.update(text)

    def update(self, text):
        self.text = text.replace("\r\n", "\n").replace("\r", "\n")
        self.lines = self.text.split("\n")
        try:
            with warnings.catch_warnings(action="ignore"):
                self.tree = parse(self.text, self.path)
            self.tree_lines = self.lines
        # The last readable tree keeps answering while the program is being typed.
        except (SyntaxError, ValueError, RecursionError):
            pass

    def line(self, row, lines=None):
        """The line with a 1-based number, empty outside the text."""
        lines = self.lines if lines is None else lines
        return lines[row - 1] if 0 < row <= len(lines) else ""

    def position(self, row, index, lines=None):
        """An LSP position: it counts UTF-16 units, `index` counts characters."""
        lines = self.lines if lines is None else lines
        row = min(max(row, 1), len(lines))
        text = self.line(row, lines)[:index]
        return {"line": row - 1, "character": len(text.encode("utf-16-le")) // 2}

    def range(self, row, start, end_row, end, lines=None):
        return {"start": self.position(row, start, lines), "end": self.position(end_row, end, lines)}

    def characters(self, row, column):
        """Turn a column of the tree, counted in UTF-8 bytes, into characters."""
        return len(self.line(row, self.tree_lines).encode()[:column].decode(errors="ignore"))

    def node_range(self, node):
        return self.range(
            node.lineno, self.characters(node.lineno, node.col_offset),
            node.end_lineno, self.characters(node.end_lineno, node.end_col_offset),
            self.tree_lines,
        )

    def name_range(self, node, name):
        """Where `name` stands inside a node that has no position for the name itself."""
        start = self.characters(node.lineno, node.col_offset)
        for row in range(node.lineno, node.end_lineno + 1):
            line = self.line(row, self.tree_lines)
            found = re.compile(rf"\b{re.escape(name)}\b").search(line, start)
            if found:
                return self.range(row, found.start(), row, found.end(), self.tree_lines)
            start = 0
        return self.node_range(node)


def _path(uri):
    parsed = urlparse(uri)
    if parsed.scheme != "file":
        return "untitled.udav"
    path = unquote(parsed.path)
    if parsed.netloc:
        path = f"//{parsed.netloc}{path}"
    elif re.match(r"/[A-Za-z]:", path):
        path = path[1:]
    return os.path.normpath(path)


def diagnostics(document):
    try:
        with warnings.catch_warnings(action="ignore"):
            compile_source(document.text, document.path)
        return []
    except SyntaxError as error:
        row = min(max(error.lineno or 1, 1), len(document.lines))
        line = document.line(row)
        start = min(max((error.offset or 1) - 1, 0), len(line))
        end_row = min(max(error.end_lineno or row, row), len(document.lines))
        end = (error.end_offset or 0) - 1
        if (end_row, end) <= (row, start):
            end_row, end = row, len(line)
        message = explanation(error)
        where = document.range(row, start, end_row, end)
    except (ValueError, RecursionError) as error:
        message, where = str(error), document.range(1, 0, 1, 0)
    return [{"range": where, "severity": 1, "source": "udav", "message": message}]


def formatting(document):
    try:
        with warnings.catch_warnings(action="ignore"):
            compile_source(document.text, document.path)
    except (SyntaxError, ValueError, RecursionError):
        return []
    result = format_source(document.text, options_for(document.path)).replace("\r\n", "\n")
    if result == document.text:
        return []
    last = len(document.lines)
    whole = document.range(1, 0, last, len(document.line(last)))
    return [{"range": whole, "newText": result}]


def _tokens(document):
    """The name tokens of the text, up to the place where the tokenizer gives up."""
    names = []
    try:
        for token in tokenize.generate_tokens(io.StringIO(document.text).readline):
            if token.type in (tokenize.NAME, tokenize.OP):
                names.append(token)
    except (SyntaxError, tokenize.TokenError):
        pass
    return names


def _name_at(document, position):
    """Return the tokens and the index of the name under the cursor."""
    row = position["line"] + 1
    units = document.line(row).encode("utf-16-le")[: position["character"] * 2]
    column = len(units.decode("utf-16-le", errors="ignore"))
    tokens = _tokens(document)
    for index, token in enumerate(tokens):
        if (token.type == tokenize.NAME and token.start[0] == row
                and token.start[1] <= column <= token.end[1]):
            return tokens, index
    return tokens, None


def _contains(node, row, column):
    if isinstance(node, ast.Module):
        return True
    return (node.lineno, node.col_offset) <= (row, column) <= (node.end_lineno, node.end_col_offset)


def _scope_chain(tree, row, column):
    """The scopes around a place, from the module inwards."""
    chain = [tree]
    for node in ast.walk(tree):
        if node is not tree and isinstance(node, _SCOPES) and _contains(node, row, column):
            chain.append(node)
    return chain


def _own_nodes(scope):
    """The nodes of a scope, without what belongs to the scopes inside it."""
    stack = list(ast.iter_child_nodes(scope))
    while stack:
        node = stack.pop()
        yield node
        if not isinstance(node, _SCOPES):
            stack += ast.iter_child_nodes(node)


def _bindings(document, scope):
    """Yield (name, range, import) for every place that gives a name a value in a scope."""
    for node in _own_nodes(scope):
        match node:
            case ast.ClassDef() | ast.FunctionDef() | ast.AsyncFunctionDef():
                yield node.name, document.name_range(node, node.name), None
            case ast.Name(ctx=ast.Store()):
                yield node.id, document.node_range(node), None
            case ast.arg():
                yield node.arg, document.name_range(node, node.arg), None
            case ast.alias() if node.name != "*":
                name = node.asname or node.name.partition(".")[0]
                yield name, document.name_range(node, name), node
            case ast.ExceptHandler(name=str(name)) | ast.MatchAs(name=str(name)) | ast.MatchStar(
                name=str(name)
            ) | ast.MatchMapping(rest=str(name)):
                yield name, document.name_range(node, name), None


def _find(document, name, row, column):
    """The first binding of a name that is visible from a place."""
    chain = _scope_chain(document.tree, row, column)
    for depth in range(len(chain) - 1, -1, -1):
        scope = chain[depth]
        # A method does not see the names of its class.
        if isinstance(scope, ast.ClassDef) and depth != len(chain) - 1:
            continue
        if any(isinstance(node, ast.Global) and name in node.names for node in _own_nodes(scope)):
            scope = chain[0]
        found = [binding for binding in _bindings(document, scope) if binding[0] == name]
        if found:
            return min(found, key=lambda binding: _order(binding[1]))
    return None


def _order(where):
    return where["start"]["line"], where["start"]["character"]


def _location(document, where):
    return {"uri": document.uri, "range": where}


def _module(document, dotted, level=0):
    """The .udav file that the import of `dotted` would load from beside the document."""
    folder = os.path.dirname(document.path)
    for _ in range(level - 1):
        folder = os.path.dirname(folder)
    if not folder:
        return None
    path = os.path.join(folder, *dotted.split("."))
    # The order of the importer: a package before a module, and .py before .udav.
    for stem in (os.path.join(path, "__init__"), path):
        if os.path.isfile(stem + ".py"):
            return None
        file = stem + ".udav"
        # A test file cannot be imported.
        if os.path.isfile(file) and not file.endswith(TEST_SUFFIX):
            try:
                with open(file, encoding="utf-8-sig") as source:
                    return Document(Path(file).resolve().as_uri(), source.read())
            except (OSError, UnicodeDecodeError):
                return None
    return None


def _top(module):
    return _location(module, module.range(1, 0, 1, 0))


def _member(module, name):
    """A name that a module defines at its top level."""
    if module.tree is None:
        return _top(module)
    found = [binding for binding in _bindings(module, module.tree) if binding[0] == name]
    return _location(module, min(found, key=lambda b: _order(b[1]))[1]) if found else None


def _imported(document, alias):
    """Return the .udav module an import reads and the name it takes from it, if any."""
    for node in ast.walk(document.tree):
        if isinstance(node, ast.Import) and alias in node.names:
            dotted = alias.name if alias.asname else alias.name.partition(".")[0]
            return _module(document, dotted), None
        if isinstance(node, ast.ImportFrom) and alias in node.names:
            base = node.module or ""
            submodule = _module(document, f"{base}.{alias.name}".lstrip("."), node.level)
            if submodule:
                return submodule, None
            return _module(document, base or "__init__", node.level), alias.name
    return None, None


def _attribute(document, owner, name, row, column):
    """`своє.name` in a class, or `module.name` of an imported .udav module."""
    if owner in ("своє", "self"):
        classes = [n for n in _scope_chain(document.tree, row, column) if isinstance(n, ast.ClassDef)]
        if not classes:
            return None
        found = [b[1] for b in _bindings(document, classes[-1]) if b[0] == name]
        for node in ast.walk(classes[-1]):
            if (isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Store)
                    and node.attr == name and isinstance(node.value, ast.Name)
                    and node.value.id == owner):
                found.append(document.name_range(node, name))
        return _location(document, min(found, key=_order)) if found else None
    binding = _find(document, owner, row, column)
    if binding and binding[2]:
        module, member = _imported(document, binding[2])
        if module and member is None:
            return _member(module, name)
    return None


def definition(document, position):
    tokens, index = _name_at(document, position)
    if index is None or document.tree is None:
        return None
    token = tokens[index]
    row, name = token.start[0], token.string
    column = len(token.line[: token.start[1]].encode())
    if index and tokens[index - 1].string == ".":
        # Only a plain owner is followed: what `f().name` or `a.b.name` is, nobody knows.
        plain = index >= 2 and tokens[index - 2].type == tokenize.NAME
        if not plain or (index >= 3 and tokens[index - 3].string == "."):
            return None
        return _attribute(document, tokens[index - 2].string, name, row, column)
    # The name of a definition is its own definition, whatever its body binds.
    for node in ast.walk(document.tree):
        if isinstance(node, _DEFINITIONS) and node.name == name and node.lineno == row:
            return _location(document, document.name_range(node, name))
    binding = _find(document, name, row, column)
    if not binding:
        return None
    where, alias = binding[1], binding[2]
    if alias:
        module, member = _imported(document, alias)
        if module:
            return _member(module, member) if member else _top(module)
    return _location(document, where)


def hover(document, position):
    tokens, index = _name_at(document, position)
    if index is None:
        return None
    token = tokens[index]
    word = token.string
    where = document.range(token.start[0], token.start[1], token.end[0], token.end[1])
    tests = document.path.endswith(TEST_SUFFIX)
    keywords = {
        other.start for other, _ in find_replacements(document.text, tests)[0]
    }
    after_dot = index and tokens[index - 1].string == "."
    text = None
    if token.start in keywords:
        original = (KEYWORDS | SOFT_KEYWORDS).get(word)
        text = f"`{word}` — `{original}` у Python" if original else f"`{TEST}` — блок тесту"
    elif not after_dot:
        binding = document.tree and _find(
            document, word, token.start[0], len(token.line[: token.start[1]].encode())
        )
        if binding:
            text = _signature(document, word, binding[1])
        elif word in BUILTINS:
            text = f"`{word}` — `{BUILTINS[word]}` у Python"
    return text and {"contents": {"kind": "markdown", "value": text}, "range": where}


def _signature(document, name, where):
    """The header and docstring of a function or class bound at `where`."""
    for node in ast.walk(document.tree):
        if (isinstance(node, _DEFINITIONS) and node.name == name
                and node.lineno == where["start"]["line"] + 1):
            body = node.body[0]
            end = body.lineno - 1 if body.lineno > node.lineno else node.lineno
            header = "\n".join(document.tree_lines[node.lineno - 1 : end]).strip()
            text = f"```udav\n{header}\n```"
            docstring = ast.get_docstring(node)
            return f"{text}\n\n{docstring}" if docstring else text
    return None


def symbols(document):
    if document.tree is None:
        return []

    def walk(body, in_class, in_function):
        found, seen = [], set()
        for node in body:
            match node:
                case ast.ClassDef():
                    found.append(symbol(node, node.name, _CLASS, walk(node.body, True, False)))
                case ast.FunctionDef() | ast.AsyncFunctionDef():
                    test = node.name.startswith(TEST_PREFIX)
                    kind = _METHOD if in_class else _FUNCTION
                    found.append(symbol(node, node.name, kind, walk(node.body, False, True), test))
                case ast.Assign() | ast.AnnAssign() if not in_function:
                    targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                    for target in targets:
                        if isinstance(target, ast.Name) and target.id not in seen:
                            seen.add(target.id)
                            where = document.node_range(target)
                            found.append({"name": target.id, "kind": _VARIABLE,
                                          "range": document.node_range(node), "selectionRange": where})
                case _:
                    inner = [
                        child for child in ast.iter_child_nodes(node)
                        if isinstance(child, (ast.stmt, ast.excepthandler, ast.match_case))
                    ]
                    found += walk(inner, in_class, in_function)
        return found

    def symbol(node, name, kind, children, test=False):
        where = document.node_range(node)
        # The range of a test starts at its own word, so there is no identifier to select.
        selection = (
            {"start": where["start"], "end": where["start"]} if test
            else document.name_range(node, name)
        )
        return {"name": name, "kind": kind, "range": where,
                "selectionRange": selection, "children": children}

    return walk(document.tree.body, False, False)


class Server:
    def __init__(self, output):
        self.output = output
        self.documents = {}
        self.stopping = False

    def send(self, message):
        body = json.dumps({"jsonrpc": "2.0", **message}).encode()
        self.output.write(b"Content-Length: %d\r\n\r\n%s" % (len(body), body))
        self.output.flush()

    def publish(self, uri, found):
        self.send({"method": "textDocument/publishDiagnostics",
                   "params": {"uri": uri, "diagnostics": found}})

    def handle(self, method, params):
        match method:
            case "initialize":
                return {
                    "capabilities": {
                        "textDocumentSync": {"openClose": True, "change": 1},
                        "documentFormattingProvider": True,
                        "definitionProvider": True,
                        "documentSymbolProvider": True,
                        "hoverProvider": True,
                    },
                    "serverInfo": {"name": "udav", "version": __version__},
                }
            case "shutdown":
                self.stopping = True
                return None
            case "textDocument/didOpen" | "textDocument/didChange":
                uri = params["textDocument"]["uri"]
                if method.endswith("Open"):
                    self.documents[uri] = Document(uri, params["textDocument"]["text"])
                else:
                    self.documents[uri].update(params["contentChanges"][-1]["text"])
                self.publish(uri, diagnostics(self.documents[uri]))
            case "textDocument/didClose":
                uri = params["textDocument"]["uri"]
                self.documents.pop(uri, None)
                self.publish(uri, [])
            case "textDocument/formatting":
                return formatting(self.documents[params["textDocument"]["uri"]])
            case "textDocument/documentSymbol":
                return symbols(self.documents[params["textDocument"]["uri"]])
            case "textDocument/definition":
                return definition(self.documents[params["textDocument"]["uri"]], params["position"])
            case "textDocument/hover":
                return hover(self.documents[params["textDocument"]["uri"]], params["position"])
            case _:
                raise _UnknownMethod(method)
        return None


def _read(stream):
    """Return the next message, or None at the end of the input."""
    length = None
    while line := stream.readline():
        if line == b"\r\n" and length is not None:
            body = stream.read(length)
            return json.loads(body) if len(body) == length else None
        name, _, value = line.partition(b":")
        if name.lower() == b"content-length":
            length = int(value)
    return None


def serve(stream=None, output=None):
    stream = stream or sys.stdin.buffer
    server = Server(output or sys.stdout.buffer)
    while message := _read(stream):
        method, request = message.get("method"), message.get("id")
        if method == "exit":
            break
        if method is None:
            continue
        try:
            result = server.handle(method, message.get("params") or {})
        except _UnknownMethod:
            if request is not None:
                server.send({"id": request, "error": {"code": -32601, "message": method}})
        # One broken request must not take the editor's server down.
        except Exception as error:
            print(f"udav lsp: {method}: {error!r}", file=sys.stderr)
            if request is not None:
                server.send({"id": request, "error": {"code": -32603, "message": str(error)}})
        else:
            if request is not None:
                server.send({"id": request, "result": result})
    return 0 if server.stopping else 1

"""udav format: rewrite the white space between tokens, keeping every line break."""

import io
import keyword
import tokenize
from dataclasses import dataclass

from udav.translate import find_replacements
from udav.words import KEYWORDS

_STARTS = {tokenize.FSTRING_START, getattr(tokenize, "TSTRING_START", None)} - {None}
_ENDS = {tokenize.FSTRING_END, getattr(tokenize, "TSTRING_END", None)} - {None}
_VALUE_WORDS = {"True", "False", "None"}


@dataclass
class Options:
    indent: str = "    "
    end_of_line: str = "\n"
    insert_final_newline: bool = True
    trim_trailing_whitespace: bool = True


@dataclass(eq=False)
class _Atom:
    """A token, a comment, or a whole f-string, which is never touched inside."""

    type: int
    text: str
    start: tuple
    end: tuple
    word: str = ""  # the Python keyword the text stands for
    level: int = 0  # of the indented block
    first: bool = False  # in its logical line; for a comment, on a line between statements
    tight: bool = False  # no space after it; for '=', none before it either


@dataclass
class _Bracket:
    subscript: bool = False
    call: bool = False  # '(', where '=' belongs to an argument or a parameter
    lambdas: int = 0  # still waiting for their ':'
    annotated: bool = False
    indent: int = 0  # of the line with the opening bracket


def format_source(source: str, options: Options) -> str:
    """Format a Udav program that compiles; its lines must end with "\\n"."""
    lines = source.split("\n")
    atoms = _read_atoms(source, lines)
    out, brackets = [], [_Bracket()]
    previous = code = None  # the last atom, and the last one that is not a comment
    indent = 0
    relative = False  # between `from` and `import`
    declares = False  # the last atom is a name whose type parameters may follow
    for atom in atoms:
        bracket = brackets[-1]
        comment = atom.type == tokenize.COMMENT
        breaks = min(atom.start[0] - previous.end[0], 3) if previous else 0
        continued = (
            breaks
            and not atom.first
            and previous.type != tokenize.COMMENT
            and "\\" in _slice(lines, previous.end, atom.start)
        )
        if continued:
            out.append(" \\")
            breaks = 1
        if breaks or not previous:
            if atom.first:
                indent = atom.level
            elif atom.text in (")", "]", "}"):
                indent = bracket.indent
            else:
                indent = bracket.indent + 1 if len(brackets) > 1 else code.level + 1
            out.append("\n" * breaks + options.indent * indent)
        elif comment:
            out.append("  ")

        if comment:
            text = atom.text
            out.append(text.rstrip() if options.trim_trailing_whitespace else text)
            previous = atom
            continue

        if atom.first:
            relative = atom.word == "from"
        _mark(atom, None if atom.first else code, bracket)
        if not breaks and not atom.first and _space(code, atom, relative):
            out.append(" ")
        out.append(atom.text)
        if atom.word == "import":
            relative = False
        if atom.text in ("(", "[", "{"):
            subscript = atom.text == "[" and not (atom.first or declares) and _ends_value(code)
            brackets.append(_Bracket(subscript, atom.text == "(", indent=indent))
        elif atom.text in (")", "]", "}"):
            brackets.pop()
        declares = not atom.first and (
            code.word in ("def", "class")
            or (code.first and code.text == "type" and atom.type == tokenize.NAME)
        )
        previous = code = atom
    if out and options.insert_final_newline:
        out.append("\n")
    return "".join(out).replace("\n", options.end_of_line)


def _slice(lines, start, end):
    (row, column), (end_row, end_column) = start, end
    part = lines[row - 1 : end_row]
    part[-1] = part[-1][:end_column]
    part[0] = part[0][column:]
    return "\n".join(part)


def _read_atoms(source, lines):
    words = {token.start: word for token, word in find_replacements(source, False)[0]}
    atoms, logical_line = [], []
    columns = [0]  # where each open block starts
    comments, outer = [], []  # comments waiting for the next statement, and the blocks then
    depth = 0  # of f-strings

    def place(level):
        for comment in comments:
            column = len(lines[comment.start[0] - 1][: comment.start[1]].expandtabs())
            comment.level = level
            for deeper in range(len(outer) - 1, level, -1):
                if outer[deeper] <= column:
                    comment.level = deeper
                    break
        comments.clear()

    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        kind = token.type
        if depth:
            depth += (kind in _STARTS) - (kind in _ENDS)
            if not depth:
                atom = logical_line[-1]
                atom.end = token.end
                atom.text = _slice(lines, atom.start, atom.end)
        elif kind == tokenize.INDENT:
            columns.append(len(token.string.expandtabs()))
        elif kind == tokenize.DEDENT:
            columns.pop()
        elif kind == tokenize.NEWLINE:
            _mark_soft_keywords(logical_line)
            logical_line = []
        elif kind == tokenize.COMMENT:
            atom = _Atom(kind, token.string, token.start, token.end)
            if not logical_line:
                atom.first = True
                if not comments:
                    outer = columns.copy()
                comments.append(atom)
            atoms.append(atom)
        elif kind not in (tokenize.NL, tokenize.ENDMARKER):
            word = words.get(token.start, token.string)
            if word not in keyword.kwlist and token.string not in KEYWORDS:
                word = words.get(token.start, "")
            atom = _Atom(kind, token.string, token.start, token.end, word)
            atom.level = len(columns) - 1
            if not logical_line:
                atom.first = True
                place(atom.level)
            if kind in _STARTS:
                atom.type, depth = tokenize.STRING, 1
            logical_line.append(atom)
            atoms.append(atom)
    place(0)
    return atoms


def _mark_soft_keywords(line):
    # The Ukrainian ones are keywords already; these are the English spellings.
    if len(line) > 2 and line[0].text in ("match", "case") and line[1].text not in (".", "=", ":"):
        depth = 0
        for atom in line[1:]:
            depth += (atom.text in ("(", "[", "{")) - (atom.text in (")", "]", "}"))
            if atom.text == ":" and not depth:
                line[0].word = line[0].text


def _ends_value(atom):
    if atom.word:
        return atom.word in _VALUE_WORDS
    if atom.type in (tokenize.NAME, tokenize.NUMBER, tokenize.STRING):
        return True
    return atom.text in (")", "]", "}", "...")


def _mark(atom, before, bracket):
    """Decide how the atom binds to its neighbours; `before` is None at a line start."""
    text = atom.text
    if atom.word == "lambda":
        bracket.lambdas += 1
    elif text == ",":
        bracket.annotated = False
    elif text == ":":
        if bracket.lambdas:
            bracket.lambdas -= 1
        elif bracket.subscript:
            atom.tight = True
        else:
            bracket.annotated = True
    elif text == "=":
        atom.tight = bool(bracket.lambdas) or (bracket.call and not bracket.annotated)
    elif text in ("+", "-", "~", "*", "**", "@"):
        after_except = before is not None and before.word == "except"
        atom.tight = not after_except and (before is None or not _ends_value(before))


def _space(previous, atom, relative):
    before, text = previous.text, atom.text
    if before in ("(", "[", "{") or text in (")", "]", "}", ",", ";"):
        return False
    if text == ".":
        # `1.real` would be a float.
        if previous.type == tokenize.NUMBER:
            return "." not in previous.text
        return bool(previous.word) and previous.word not in _VALUE_WORDS
    if before == "." or (relative and before == "..."):
        return atom.word == "import"
    if text == ":":
        return before == ","
    if text == "*" and previous.word == "except":
        return False
    if text == "=":
        return not atom.tight
    if previous.tight:
        return False
    if text in ("(", "["):
        return not _ends_value(previous)
    return True

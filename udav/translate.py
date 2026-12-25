import ast
import io
import tokenize

from udav.words import KEYWORDS, SOFT_KEYWORDS

_LAYOUT = {tokenize.COMMENT, tokenize.NL, tokenize.INDENT, tokenize.DEDENT}


def translate(source: str) -> str:
    """Translate Udav source to Python, keeping every line on its number."""
    return _translate(source)[0]


def parse(source: str, filename: str) -> ast.Module:
    """Parse Udav source to a Python AST whose columns point into the Udav lines."""
    python, edits = _translate(source)
    # Not ast.parse(): its frame would show in the traceback of a syntax error.
    tree = compile(python, filename, "exec", ast.PyCF_ONLY_AST, dont_inherit=True)
    for node in ast.walk(tree):
        if getattr(node, "col_offset", None) is not None:
            node.col_offset = _original_column(edits.get(node.lineno, ()), node.col_offset)
            node.end_col_offset = _original_column(
                edits.get(node.end_lineno, ()), node.end_col_offset
            )
    return tree


def _translate(source):
    # Not splitlines(): tokenize counts only "\n", not form feeds or U+2028.
    lines = source.split("\n")
    edits = {}
    # Right to left, so that earlier columns stay valid.
    for token, word in reversed(list(_replacements(source))):
        row, start = token.start
        line = lines[row - 1]
        lines[row - 1] = line[:start] + word + line[token.end[1]:]
        # AST columns count UTF-8 bytes, unlike token columns.
        edit = len(line[:start].encode()), len(token.string.encode()), len(word)
        edits.setdefault(row, []).insert(0, edit)
    return "\n".join(lines), edits


def _original_column(edits, column):
    shift = 0
    for start, old_length, new_length in edits:
        if column < start + shift + new_length:
            break
        shift += new_length - old_length
    return column - shift


def _replacements(source):
    logical_line = []
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type == tokenize.NEWLINE:
            yield from _translate_logical_line(logical_line)
            logical_line = []
        elif token.type not in _LAYOUT:
            logical_line.append(token)


def _translate_logical_line(tokens):
    for index, token in enumerate(tokens):
        if token.type != tokenize.NAME:
            continue
        if token.string in KEYWORDS:
            yield token, KEYWORDS[token.string]
        elif (
            index == 0
            and token.string in SOFT_KEYWORDS
            and tokens[-1].exact_type == tokenize.COLON
        ):
            yield token, SOFT_KEYWORDS[token.string]

import ast
import io
import tokenize
import warnings

from udav.testing import TEST_SUFFIX, build_tests
from udav.words import KEYWORDS, SOFT_KEYWORDS, TEST

_LAYOUT = {tokenize.COMMENT, tokenize.NL, tokenize.INDENT, tokenize.DEDENT}


def translate(source: str) -> str:
    """Translate Udav source to Python, keeping every line on its number."""
    python, _, _, failure = _translate(source)
    if failure:
        raise failure
    return python


def parse(source: str, filename: str) -> ast.Module:
    """Parse Udav source to a Python AST whose columns point into the Udav lines."""
    # A tokenizer failure is left to compile(), which knows where an unclosed bracket is.
    tests = filename.endswith(TEST_SUFFIX)
    python, edits, test_rows, _ = _translate(source, tests)
    try:
        tree = _parse_python(python, filename)
    except SyntaxError:
        translated = python.split("\n")

        def column(row, offset):
            before = translated[row - 1][: offset - 1]
            return _original_column(edits.get(row, ()), len(before.encode()))

        # For a real file CPython quotes its line, and counts the column in it, although it has
        # parsed another one. Under a made-up name both come from the translation.
        with warnings.catch_warnings(action="ignore"):
            try:
                _parse_python(python, "<udav>")
            except SyntaxError as error:
                for row in test_rows:
                    block = f"after 'with' statement on line {row}"
                    error.msg = error.msg.replace(block, block.replace("with", TEST))
                raise _relocate(error, source, filename, column) from None
        raise
    for node in ast.walk(tree):
        if getattr(node, "col_offset", None) is not None:
            node.col_offset = _original_column(edits.get(node.lineno, ()), node.col_offset)
            node.end_col_offset = _original_column(
                edits.get(node.end_lineno, ()), node.end_col_offset
            )
    if tests:
        build_tests(tree, test_rows, source, filename)
    return tree


def compile_source(source: str, filename: str):
    """Compile Udav source; tracebacks and syntax errors point into the Udav lines."""
    tree = parse(source, filename)
    try:
        # PYTHONOPTIMIZE would strip the assertions, and every test would pass.
        optimize = 0 if filename.endswith(TEST_SUFFIX) else -1
        return compile(tree, filename, "exec", dont_inherit=True, optimize=optimize)
    except SyntaxError as error:
        # Raised from the AST, so the columns are original ones already, counted in bytes.
        raise _relocate(error, source, filename, lambda row, offset: offset - 1) from None


def _parse_python(python, filename):
    # Not ast.parse(): its frame would show in the traceback of a syntax error.
    return compile(python, filename, "exec", ast.PyCF_ONLY_AST, dont_inherit=True)


def _relocate(error, source, filename, byte_column):
    """Return a copy of a SyntaxError that quotes the Udav line."""
    lines = source.split("\n")

    def line(row):
        return lines[row - 1] if row and 0 < row <= len(lines) else ""

    def position(row, offset):
        if not line(row) or not offset or offset < 1:
            return offset
        return len(line(row).encode()[: byte_column(row, offset)].decode(errors="ignore")) + 1

    text = line(error.lineno)
    offset = position(error.lineno, error.offset)
    end_offset = position(error.end_lineno, error.end_offset)
    if isinstance(error, IndentationError):
        # Python points at the end of the line or into the indentation, where no marker shows.
        offset, end_offset = len(text) - len(text.lstrip()) + 1, None
    location = filename, error.lineno, offset, text + "\n", error.end_lineno, end_offset
    return type(error)(error.msg, location)


def _translate(source, tests=False):
    # Not splitlines(): tokenize counts only "\n", not form feeds or U+2028.
    lines = source.split("\n")
    edits = {}
    replacements, failure = find_replacements(source, tests)
    test_rows = {token.start[0] for token, _ in replacements if token.string == TEST}
    # Right to left, so that earlier columns stay valid.
    for token, word in reversed(replacements):
        row, start = token.start
        line = lines[row - 1]
        lines[row - 1] = line[:start] + word + line[token.end[1]:]
        # AST columns count UTF-8 bytes, unlike token columns.
        edit = len(line[:start].encode()), len(token.string.encode()), len(word)
        edits.setdefault(row, []).insert(0, edit)
    return "\n".join(lines), edits, test_rows, failure


def _original_column(edits, column):
    shift = 0
    for start, old_length, new_length in edits:
        if column < start + shift + new_length:
            break
        shift += new_length - old_length
    return column - shift


def find_replacements(source, tests, keywords=KEYWORDS, soft_keywords=SOFT_KEYWORDS):
    """Return the tokens to replace and the error that stopped the tokenizer, if any."""
    replacements, logical_line = [], []
    rules = tests, keywords, soft_keywords
    try:
        for token in tokenize.generate_tokens(io.StringIO(source).readline):
            if token.type == tokenize.NEWLINE:
                replacements += _translate_logical_line(logical_line, *rules)
                logical_line = []
            elif token.type not in _LAYOUT:
                logical_line.append(token)
    except (SyntaxError, tokenize.TokenError) as failure:
        replacements += _translate_logical_line(logical_line, *rules)
        return replacements, failure
    return replacements, None


def _translate_logical_line(tokens, tests, keywords, soft_keywords):
    for index, token in enumerate(tokens):
        if token.type != tokenize.NAME:
            continue
        if token.string in keywords:
            yield token, keywords[token.string]
        elif (
            index == 0
            and token.string in soft_keywords
            and tokens[-1].exact_type == tokenize.COLON
        ):
            yield token, soft_keywords[token.string]
        elif (
            tests
            and index == 0
            and token.string == TEST
            and len(tokens) > 1
            and tokens[1].type == tokenize.STRING
        ):
            # build_tests turns the `with` into a function.
            yield token, "with"

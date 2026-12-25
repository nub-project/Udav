import io
import tokenize

from udav.words import KEYWORDS, SOFT_KEYWORDS

_LAYOUT = {tokenize.COMMENT, tokenize.NL, tokenize.INDENT, tokenize.DEDENT}


def translate(source: str) -> str:
    """Translate Udav source to Python, keeping every line on its number."""
    # Not splitlines(): tokenize counts only "\n", not form feeds or U+2028.
    lines = source.split("\n")
    # Right to left, so that earlier columns stay valid.
    for token, word in reversed(list(_replacements(source))):
        row, start = token.start
        line = lines[row - 1]
        lines[row - 1] = line[:start] + word + line[token.end[1]:]
    return "\n".join(lines)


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

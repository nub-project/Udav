"""Tracebacks of uncaught exceptions in Ukrainian."""

import os
import re
import sys
import traceback

from udav.words import BUILTINS, KEYWORDS, SOFT_KEYWORDS

_PACKAGE = os.path.dirname(__file__) + os.sep

_WORDS = {original: word for word, original in BUILTINS.items()} | {"NoneType": "нічого"}

_KEYWORDS = {original: word for word, original in (KEYWORDS | SOFT_KEYWORDS).items()}

_HEADERS = {
    "Exception Group Traceback (most recent call last):": (
        "Трасування групи винятків (найновіший виклик останній):"
    ),
    "Traceback (most recent call last):": "Трасування (найновіший виклик останній):",
    "The above exception was the direct cause of the following exception:": (
        "Наведений вище виняток став прямою причиною такого:"
    ),
    "During handling of the above exception, another exception occurred:": (
        "Під час обробки наведеного вище винятку стався інший:"
    ),
}


def report(kind, exception, trace):
    """A sys.excepthook for Udav programs."""
    summary = traceback.TracebackException(kind, exception, trace)
    _prepare(summary, exception)
    sys.stdout.flush()
    for chunk in summary.format():
        # A header is a chunk of its own, possibly behind the margin of an exception group.
        header = chunk.strip(" |+\n")
        if header in _HEADERS:
            chunk = chunk.replace(header, _HEADERS[header])
        # The location of a syntax error, which is not a frame of the stack.
        chunk = re.sub(
            r'\A([ |]*)File "(.*)", line (\d+)\n\Z', r'\1Файл "\2", рядок \3\n', chunk
        )
        sys.stderr.write(chunk)


def explanation(error):
    """Return the message of a syntax error without its location."""
    return _explain(error) or error.msg


def describe(exception):
    """Return an exception as one message and the frame of the program that raised it."""
    summary = traceback.TracebackException.from_exception(exception)
    _prepare(summary, exception)
    message = "".join(summary.format_exception_only()).strip()
    return message, summary.stack[-1] if summary.stack else None


def _prepare(summary, exception):
    summary.stack = _Stack(_program_frames(summary.stack))
    explanation = _explain(exception)
    if explanation and isinstance(exception, SyntaxError):
        # Its format also quotes the line, so only the message is replaced.
        summary.msg = explanation
    elif explanation:
        suggestion = re.search(r"Did you mean:? '([^']+)'", "".join(summary.format_exception_only()))
        if suggestion:
            explanation += f". Можливо, ви мали на увазі '{suggestion[1]}'?"
        lines = [f"{type(exception).__qualname__}: {explanation}\n"]
        lines += [f"{note}\n" for note in summary.__notes__ or ()]
        summary.format_exception_only = lambda **_: lines
    if summary.__cause__:
        _prepare(summary.__cause__, exception.__cause__)
    if summary.__context__:
        _prepare(summary.__context__, exception.__context__)
    if summary.exceptions:
        for child, inner in zip(summary.exceptions, exception.exceptions):
            _prepare(child, inner)


def _program_frames(frames):
    # Everything up to cli._run is how Python and Udav got to the program.
    launcher = _PACKAGE + "cli.py"
    for index, frame in enumerate(frames):
        if frame.filename == launcher and frame.name == "_run":
            frames = frames[index + 1 :]
            break
    return [
        frame
        for frame in frames
        if not frame.filename.startswith((_PACKAGE, "<frozen importlib"))
    ]


class _Stack(traceback.StackSummary):
    def format_frame_summary(self, frame_summary, **kwargs):
        return re.sub(
            r'\A  File "(.*)", line (\d+), in ',
            r'  Файл "\1", рядок \2, у ',
            super().format_frame_summary(frame_summary, **kwargs),
        )

    def format(self, **kwargs):
        return [
            re.sub(
                r"\A  \[Previous line repeated (\d+) more times?\]",
                r"  [Попередній рядок повторено ще разів: \1]",
                line,
            )
            for line in super().format(**kwargs)
        ]


def _explain(exception):
    """Return the Ukrainian message of a known exception, or None to keep Python's."""
    # Exact types only: a subclass may give the same message another meaning.
    if type(exception) is FileNotFoundError:
        if exception.filename is None:
            return None
        names = [exception.filename, exception.filename2]
        return "файл або теку не знайдено: " + " -> ".join(
            repr(os.fspath(name)) for name in names if name is not None
        )
    # str() of a SyntaxError also names the file and the line.
    message = exception.msg if isinstance(exception, SyntaxError) else str(exception)
    for kind, pattern, explanation in _MESSAGES:
        if type(exception) is kind and (match := re.fullmatch(pattern, str(message))):
            return explanation(*match.groups()) if callable(explanation) else explanation


def _word(name):
    return _WORDS.get(name, name)


def _call(name):
    owner, dot, method = name.partition(".")
    return f"{_word(owner)}{dot}{method}()"


def _addition(left, right):
    return f"не можна додати {_word(left)} і {_word(right)}"


def _missing(function, names):
    return f"{_call(function)}: бракує обов'язкових аргументів: " + ", ".join(
        re.findall(r"'\w+'", names)
    )


def _count(function, expected, given):
    return f"{_call(function)} приймає аргументів: {expected}, а передано: {given}"


def _positional(function, least, most, given):
    expected = f"від {least} до {most}" if least else most
    return f"{_call(function)} приймає позиційних аргументів: {expected}, а передано: {given}"


def _builtin_count(function, bound, expected, given):
    bound = {"at least": "щонайменше ", "at most": "щонайбільше "}.get(bound, "")
    return _count(function, bound + expected, given)


def _not_integer(base, value):
    suffix = "" if base == "10" else f" за основою {base}"
    return f"{_call('int')}: {value} не є цілим числом{suffix}"


def _mismatched(closing, opening, line):
    where = f" у рядку {line}" if line else ""
    return f"дужка '{closing}' не відповідає відкритій дужці '{opening}'{where}"


def _block(statement, definition, line):
    if statement:
        after = "'" + re.sub(r"\w+", lambda word: _KEYWORDS.get(word[0], word[0]), statement) + "'"
    else:
        after = {"function": "заголовка функції", "class": "заголовка класу"}[definition]
    return f"після {after} (рядок {line}) очікується блок з відступом"


_NUMBER = "(int|float|complex)"
_SEQUENCES = {"list": "списку", "string": "рядка", "tuple": "кортежу", "range object": "діапазону"}

_MESSAGES = (
    (SyntaxError, r"expected ':'", "пропущено ':'"),
    (SyntaxError, r"'(.)' was never closed", "дужку '{}' не закрито".format),
    (SyntaxError, r"unmatched '(.)'", "зайва дужка '{}'".format),
    (SyntaxError,
     r"closing parenthesis '(.)' does not match opening parenthesis '(.)'(?: on line (\d+))?",
     _mismatched),
    (SyntaxError, r"unterminated (?:[ft]-)?string literal .+", "рядок не закрито лапкою"),
    (SyntaxError, r"unterminated triple-quoted (?:[ft]-)?string literal .+",
     "рядок у потрійних лапках не закрито"),
    (SyntaxError, r"([ft])-string: expecting '}'", "у {}-рядку бракує '}}'".format),
    (SyntaxError, r"unexpected EOF while parsing", "файл закінчився посеред інструкції"),
    (SyntaxError, r"invalid syntax", "неправильний синтаксис"),
    (SyntaxError, r"invalid syntax\. Perhaps you forgot a comma\?",
     "неправильний синтаксис. Можливо, пропущено кому?"),
    (SyntaxError, r"invalid syntax\. Maybe you meant '==' or ':=' instead of '='\?",
     "неправильний синтаксис. Можливо, замість '=' потрібно '==' або ':='?"),
    (IndentationError,
     r"expected an indented block after (?:'(.+)' statement|(function|class) definition)"
     r" on line (\d+)", _block),
    (IndentationError, r"unexpected indent", "зайвий відступ"),
    (IndentationError, r"unindent does not match any outer indentation level",
     "відступ не збігається з жодним із зовнішніх рівнів"),
    (TabError, r"inconsistent use of tabs and spaces in indentation",
     "у відступах змішано табуляції та пробіли"),
    (NameError, r"name '(.+)' is not defined", "назву '{}' не визначено".format),
    (
        UnboundLocalError,
        r"cannot access local variable '(.+)' where it is not associated with a value",
        "локальна змінна '{}' ще не має значення".format,
    ),
    (
        NameError,
        r"cannot access free variable '(.+)' where it is not associated with a value"
        r" in enclosing scope",
        "змінна '{}' із зовнішньої функції ще не має значення".format,
    ),
    (TypeError, rf'can only concatenate str \(not "{_NUMBER}"\) to str',
     lambda number: _addition("str", number)),
    (TypeError, rf"unsupported operand type\(s\) for \+=?: '{_NUMBER}' and '(str)'", _addition),
    (TypeError, rf"unsupported operand type\(s\) for \+=?: '(str)' and '{_NUMBER}'", _addition),
    (TypeError, r"(.+)\(\) missing \d+ required .*arguments?: (.+)", _missing),
    (TypeError, r"(.+)\(\) takes (?:from (\d+) to )?(\d+) positional arguments? but (\d+)"
     r"(?: positional arguments? \(and \d+ keyword-only arguments?\))? (?:was|were) given",
     _positional),
    (TypeError, r"(.+)\(\) takes exactly one argument \((\d+) given\)",
     lambda function, given: _count(function, 1, given)),
    (TypeError, r"(.+)\(\) takes (at least|at most) (\d+) (?:positional )?arguments? \((\d+) given\)",
     _builtin_count),
    (TypeError, r"(.+)\(\) missing required argument ('.+?')(?: \(pos \d+\))?", _missing),
    (TypeError, r"(.+?)(?:\(\))? (?:takes|expected) (?:(at least|at most) )?(\d+) arguments?, got (\d+)",
     _builtin_count),
    (TypeError, r"(.+)\(\) takes no arguments(?: \(\d+ given\))?",
     lambda function: f"{_call(function)} не приймає аргументів"),
    (TypeError, r"(.+)\(\) got an unexpected keyword argument '(.+?)'(?:\. Did you mean.*)?",
     lambda function, name: f"{_call(function)} не має аргументу '{name}'"),
    (TypeError, r"(.+)\(\) got multiple values for argument '(.+)'",
     lambda function, name: f"{_call(function)}: аргумент '{name}' передано двічі"),
    (TypeError, r"'(.+)' object is not callable",
     lambda name: f"значення типу {_word(name)} не можна викликати як функцію"),
    (ValueError, r"invalid literal for int\(\) with base (\d+): (.+)", _not_integer),
    (ValueError, r"could not convert string to float: (.+)",
     lambda value: f"{_call('float')}: {value} не є числом"),
    # The longer forms are those of Python 3.12 and 3.13.
    (ZeroDivisionError,
     r"(?:(?:float|integer|complex) )?(?:floor )?(?:division(?: or modulo)?|modulo)(?: by zero)?"
     r"|float divmod\(\)",
     "ділення на нуль"),
    (ZeroDivisionError, r".+ cannot be raised to a negative power|zero to a negative.* power",
     "нуль не можна піднести до від'ємного степеня"),
    (IndexError, r"(list|string|tuple|range object) index out of range",
     lambda name: f"індекс поза межами {_SEQUENCES[name]}"),
    (IndexError, r"(?:list assignment|pop) index out of range", "індекс поза межами списку"),
    (IndexError, r"pop from empty list", "не можна вийняти елемент із порожнього списку"),
    (KeyError, r"'pop from an empty set'", "не можна вийняти елемент із порожньої множини"),
    (KeyError, r"'popitem\(\): dictionary is empty'",
     "не можна вийняти елемент із порожнього словника"),
    (KeyError, r"(.+)", "немає ключа {}".format),
    (AttributeError, r"'(.+)' object has no attribute '(.+?)'",
     lambda name, attribute: f"об'єкт типу {_word(name)} не має атрибута '{attribute}'"),
    (AttributeError, r"type object '(.+)' has no attribute '(.+?)'",
     lambda name, attribute: f"тип {_word(name)} не має атрибута '{attribute}'"),
    (AttributeError, r"module '(.+)' has no attribute '(.+?)'",
     "модуль '{}' не має атрибута '{}'".format),
    (ModuleNotFoundError, r"No module named '([^']+\.test)'(?:;.*)?",
     "немає модуля '{}' (тестові файли *.test.udav не імпортуються)".format),
    (ModuleNotFoundError, r"No module named '([^']+)'", "немає модуля '{}'".format),
    (ModuleNotFoundError, r"No module named '([^']+)'; '([^']+)' is not a package",
     "немає модуля '{}': '{}' не є пакетом".format),
)

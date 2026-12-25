---
title: Running
description: Everything about running and checking programs — arguments, exit codes, encoding, modules and libraries.
---

This page describes in detail how Udav runs a program. A short overview of all commands is on the [Command line](/Udav/en/getting-started/command-line/) page.

```text
udav програма.udav [arguments...]   run
udav --check програма.udav          check the syntax without running
udav --version                      show the version
udav --help                         show the help
```

If you do not have the `udav` command but have a [clone of the repository](/Udav/en/getting-started/installation/#from-the-repository), write `python tools/udav.py`.

## Running a program

Everything after the file name goes to the program in the list `sys.argv`, including words starting with `-`. The file name `аргументи.udav` means "arguments", and `один` means "one":

```udav title="аргументи.udav"
підключи sys

друкуй(sys.argv[1:])
```

```bash run
udav аргументи.udav один --help
```

```text
['один', '--help']
```

The exception: `-o output` right after a `.udav` file, where the output ends in `.py`, is a [conversion into Python](/Udav/en/tools/convert/).

When running, `__name__` equals `"__main__"`, `__file__` holds the full path of the program, and the modules next to it can be [imported](/Udav/en/language/modules/) no matter which folder you run it from.

A [test file](/Udav/en/tools/testing/) `*.test.udav` cannot be run this way: there is `udav test` for it.

## Checking without running

`--check` checks one file and executes nothing in it. If all is well, the command is silent and returns `0`, otherwise it [explains the error](/Udav/en/tools/errors/) and returns `1`. The file below is a draft (`чернетка`) saying "Still writing":

```udav title="чернетка.udav"
друкуй("Ще пишу"
```

```bash run error
udav --check чернетка.udav
```

```text
  Файл "/проєкт/чернетка.udav", рядок 1
    друкуй("Ще пишу"
          ^
SyntaxError: дужку '(' не закрито
```

The message says "the bracket '(' is not closed". Only the syntax is checked: an unknown name or a wrong type shows up only during execution.

## Exit code

| Code | When |
| --- | --- |
| `0` | The program ran to the end |
| `1` | An uncaught exception, a syntax error, or the file could not be read |
| `2` | A wrong invocation, such as `udav` without arguments |
| other | The one the program set itself: `sys.exit(3)` |

```udav title="вихід.udav"
підключи sys

sys.exit(3)
```

```bash run error
udav вихід.udav
```

## Encoding

`.udav` files are read as UTF-8, with or without a BOM. Input, output and error messages are UTF-8 too, including when on Windows they are redirected to a file or another program. If a file is saved in another encoding, save it in your editor as UTF-8.

## Python libraries

Udav runs a program with the Python found in `PATH` (`python` on Windows, `python3` on Linux and macOS). So in an activated venv all libraries installed into it with pip are available.

## Importing

- `.udav` imports `.udav` modules and packages, including relatively (`із . підключи сусід`, "from . import neighbour"), as well as everything Python can import.
- If `m.py` and `m.udav` lie side by side, `m.py` wins.
- No `.pyc` cache is written for `.udav`.

Python code can import `.udav` modules too, if it first does `import udav`. For that the Udav package has to be available to that Python, for example [installed from the repository](/Udav/en/getting-started/installation/#from-the-repository) with `pip install .`.

```python
import udav
import привітання  # привітання.udav

привітання.привітати("Оля")
```

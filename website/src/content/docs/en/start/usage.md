---
title: Usage
description: How to run and check .udav files.
---

Udav files have the `.udav` extension. Run the commands below from the repository root (see [installation](../install/)). On Linux and macOS write `python3` instead of `python`.

## Run

```bash
python tools/udav.py test/run/greeting_function.udav
```

Everything after the file name goes to the program itself, in `sys.argv`:

```bash
python tools/udav.py program.udav first second
```

## Check the syntax

`--check` translates and compiles the file without running it. It prints nothing when there are no errors.

```bash
python tools/udav.py --check program.udav
```

## Tests

`python tools/udav.py test` runs the `тест` blocks of `*.test.udav` files in the current folder and below. See [Tests](../../tools/testing/) for how to write them.

## Formatting

`python tools/udav.py format` rewrites the `.udav` files in the current folder and below: it fixes indentation and spaces and keeps at most two blank lines in a row. Line breaks and comments stay, and the program does what it did before. A file with a syntax error is left untouched.

```bash
python tools/udav.py format                 # every .udav file
python tools/udav.py format --check folder  # list what would change, change nothing
python tools/udav.py format --stdout program.udav  # print the result
python tools/udav.py format -               # from standard input
```

`.editorconfig` sets the style: it is read from the folder of the file upwards until `root = true`, and nearer files win. The sections `[*]`, `[**]`, `[*.udav]` and `[*.{udav,py}]` apply.

| Key | Default | Other values |
| --- | --- | --- |
| `indent_style` | `space` | `tab` |
| `indent_size` | `4` | a number, or `tab` to use `tab_width` |
| `tab_width` | not set | a number |
| `end_of_line` | `lf` | `crlf` |
| `insert_final_newline` | `true` | `false` |
| `trim_trailing_whitespace` | `true` | `false` (keeps the spaces at the end of comments) |

## All commands

| Command | What it does |
| --- | --- |
| `python tools/udav.py program.udav [arguments...]` | Runs a program |
| `python tools/udav.py --check program.udav` | Checks the syntax without running |
| `python tools/udav.py test [paths] [--filter text]` | Runs the tests of `*.test.udav` files |
| `python tools/udav.py format [paths] [--check\|--stdout]` | Formats `.udav` files |
| `python tools/udav.py --version` | Shows the version |
| `python tools/udav.py --help` | Shows help |

The help and Udav's own messages are in Ukrainian.

## Exit code

- When running a program: the program's own code.
- `udav test`: `1` if anything failed. Finding no tests is not an error.
- `udav format`: `1` if a file could not be formatted or `--check` found something to change.
- `1`: an error, including a syntax error or an unreadable file.
- `2`: a wrong invocation.

Files are read as UTF-8 (a BOM is allowed), and input and output are UTF-8 too.

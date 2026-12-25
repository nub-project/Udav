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

`python tools/udav.py format` rewrites the `.udav` files in the current folder and below into one style. See [Formatter](../../tools/format/) for its options and settings.

## Convert between Udav and Python

A command with `-o` translates a file, in the direction given by the extensions. Comments and formatting are kept.

```bash
python tools/udav.py test/run/greeting_function.udav -o greeting.py
python tools/udav.py greeting.py -o greeting.udav
```

Translating to Udav is refused when the Python file has a name that is a Udav word (a variable `серед`, say), and translating to Python when a built-in name cannot be replaced without changing the meaning. The names and line numbers are printed, and no file is written.

## All commands

| Command | What it does |
| --- | --- |
| `python tools/udav.py program.udav [arguments...]` | Runs a program |
| `python tools/udav.py --check program.udav` | Checks the syntax without running |
| `python tools/udav.py test [paths] [--filter text]` | Runs the tests of `*.test.udav` files |
| `python tools/udav.py format [paths] [--check\|--stdout]` | Formats `.udav` files |
| `python tools/udav.py input.udav -o output.py` | Translates to Python |
| `python tools/udav.py input.py -o output.udav` | Translates to Udav |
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

---
title: Usage
description: How to run and check .udav files.
---

Udav files have the `.udav` extension. Run the commands below from the repository root (see [installation](../install/)). On Linux and macOS write `python3` instead of `python`.

## Run

```bash
python -m udav examples/example_0.udav
```

Everything after the file name goes to the program itself, in `sys.argv`:

```bash
python -m udav program.udav first second
```

## Check the syntax

`--check` translates and compiles the file without running it. It prints nothing when there are no errors.

```bash
python -m udav --check program.udav
```

## Tests

Tests go in `*.test.udav` files:

```udav
тест "додає числа":
    переконайся 2 + 2 == 4
```

`python -m udav test` runs all such files in the current folder and below. You can name files or folders, and `--filter text` keeps the tests whose name contains the text.

```text
PASS додає числа
1 пройдено, 0 провалено
```

For `переконайся a == b` the `FAIL` line shows both values. Every test runs in a process of its own, so the code outside the tests runs again for each of them. `тест` blocks go only at the top level of the file, each with its own name. Test files cannot be imported or run as programs.

## All commands

| Command | What it does |
| --- | --- |
| `python -m udav program.udav [arguments...]` | Runs a program |
| `python -m udav --check program.udav` | Checks the syntax without running |
| `python -m udav test [paths] [--filter text]` | Runs the tests of `*.test.udav` files |
| `python -m udav --version` | Shows the version |
| `python -m udav --help` | Shows help |

The help and Udav's own messages are in Ukrainian.

## Exit code

- When running a program: the program's own code.
- `udav test`: `1` if anything failed. Finding no tests is not an error.
- `1`: an error, including a syntax error or an unreadable file.
- `2`: a wrong invocation.

Files are read as UTF-8 (a BOM is allowed), and input and output are UTF-8 too.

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

`python -m udav test` runs the `тест` blocks of `*.test.udav` files in the current folder and below. See [Tests](../../tools/testing/) for how to write them.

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

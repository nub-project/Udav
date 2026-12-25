---
title: Command line
description: The udav commands for running, checking, testing, formatting and converting.
---

```text
udav програма.udav [arguments...]   run
udav --check програма.udav          check the syntax without running
udav вхід.udav -o вихід.py          convert into Python
udav вхід.py -o вихід.udav          convert into Udav
udav format [paths]                 format .udav files
udav test [paths] [--filter text]   run the tests from *.test.udav files
udav lsp                            language server for editors
udav --version                      show the version
udav --help                         show the help
```

In these examples `програма` means "program", `вхід` "input" and `вихід` "output".

If you did not install the `udav` command but [cloned the repository](/Udav/en/getting-started/installation/#from-the-repository), write `python tools/udav.py` instead of it, from the repository root (`python3` on Linux and macOS).

## Running

```bash
udav програма.udav
```

The words after the file name are called **arguments**. The program itself gets them in the list `sys.argv`, whose first item is the file name. The file `вітання.udav` ("greetings") greets each name it is given:

```udav title="вітання.udav"
підключи sys

для прізвисько серед sys.argv[1:]:
    друкуй("Привіт,", прізвисько)
```

```bash run
udav вітання.udav Оля Ігор
```

```text
Привіт, Оля
Привіт, Ігор
```

More about arguments, encoding, libraries and exit codes: [Running](/Udav/en/tools/running/).

## Checking the syntax

`--check` checks that the file follows the rules of the language but does not execute it. If there are no errors, the command prints nothing.

```bash
udav --check програма.udav
```

## Tests, formatting, conversion

- `udav test` runs the `тест` blocks from `*.test.udav` files in the current folder and below: [Tests](/Udav/en/tools/testing/).
- `udav format` rewrites `.udav` files in one style; with `--check` it only lists what would change: [Formatter](/Udav/en/tools/format/).
- `udav lsp` starts the language server for editors: [Editors](/Udav/en/tools/editors/).
- `udav вхід -o вихід` converts between `.udav` and `.py`: [Converting between Udav and Python](/Udav/en/tools/convert/).

## Exit code

Every program reports a number to the system when it finishes. `0` means success; scripts rely on this.

- When running: the code of the program itself.
- `udav test`: `1` if anything failed. Finding no tests is not an error.
- `udav format`: `1` if a file could not be formatted or `--check` found something to change.
- `1`: an error, including a syntax error or a file that could not be read.
- `2`: a wrong invocation.

Files are read as UTF-8 (a BOM is allowed), and input and output are UTF-8 too.

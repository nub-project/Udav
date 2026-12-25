---
title: Formatter
description: How to format .udav files with udav format and set the style in .editorconfig.
---

`python tools/udav.py format` rewrites `.udav` files into one style. It changes only indentation, the spaces between tokens and blank lines, so the program does what it did before.

## Example

`привіт.udav` (the function greets `імя`, a name, `раз` times):

```udav
функція привітання(імя,раз = 2):
  для _ серед діапазон( раз ):
    друкуй ("Привіт,",імя)   # вітаємо




привітання( "Оля",раз=1 )
```

```bash
python tools/udav.py format привіт.udav
```

After formatting:

```udav
функція привітання(імя, раз=2):
    для _ серед діапазон(раз):
        друкуй("Привіт,", імя)  # вітаємо


привітання("Оля", раз=1)
```

At most two blank lines in a row remain. Line breaks are neither added nor removed, and comments and the contents of strings, f-strings included, stay as they are.

## Running

```bash
python tools/udav.py format                          # every .udav in the current folder and below
python tools/udav.py format folder program.udav      # only the named folders and files
python tools/udav.py format --check                  # list what would change, change nothing
python tools/udav.py format --stdout program.udav    # print the result for one file
python tools/udav.py format -                        # from standard input to standard output
```

| Exit code | When |
| --- | --- |
| `0` | All is well |
| `1` | `--check` found something to format, or a file could not be read, written or compiled |
| `2` | A wrong invocation: unknown option, missing path, `--stdout` not for one file |

A file with a syntax error is left untouched: Udav [explains the error](../errors/) and formats the other files.

## Style

`.editorconfig` files set the style: they are read from the folder of the file upwards until one that has `root = true`, and nearer files win. The sections `[*]`, `[**]`, `[*.udav]` and `[*.{udav,py}]` apply; others are skipped, and so are unknown values. Standard input takes the settings of the current folder.

```ini
root = true

[*.udav]
indent_size = 2
```

| Key | Default | Other values |
| --- | --- | --- |
| `indent_style` | `space` | `tab` |
| `indent_size` | `4` | a number, or `tab` to use `tab_width` |
| `tab_width` | `4` | a number; applies only with `indent_size = tab` |
| `end_of_line` | `lf` | `crlf` |
| `insert_final_newline` | `true` | `false` |
| `trim_trailing_whitespace` | `true` | `false` (keeps the spaces at the end of comments) |

## Line endings in Git

Git on Windows with `core.autocrlf` gives files CRLF line endings, while the formatter writes LF by default, so `--check` lists all such files. Add this line to `.gitattributes`, then check the files out again or format them:

```text
*.udav text eol=lf
```

The other way is `end_of_line = crlf` in `.editorconfig`, if the files must have CRLF everywhere.

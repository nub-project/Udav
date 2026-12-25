---
title: Formatter
description: How to format .udav files with udav format and set the style through .editorconfig.
---

`udav format` rewrites `.udav` files in one style. It changes only indentation, spaces between tokens and blank lines, so the program does the same as before.

## Example

`привіт.udav`:

```udav title="привіт.udav"
функція привітання(імя,раз = 2):
  для _ серед діапазон( раз ):
    друкуй ("Привіт,",імя)   # вітаємо




привітання( "Оля",раз=1 )
```

`--check` only names the files that would change, and returns `1`:

```bash run error
udav format --check привіт.udav
```

```text
привіт.udav
```

```bash run
udav format привіт.udav
```

After formatting:

```udav title="привіт.udav" result
функція привітання(імя, раз=2):
    для _ серед діапазон(раз):
        друкуй("Привіт,", імя)  # вітаємо


привітання("Оля", раз=1)
```

At most two blank lines in a row remain. Line breaks are neither added nor removed, and comments and the contents of strings, f-strings included, are not changed.

## Running

```bash
udav format                          # all .udav in the current folder and below
udav format тека програма.udav       # only the named folders and files
udav format --check                  # list what would change, touching nothing
udav format --stdout програма.udav   # print the result for one file
udav format -                        # from standard input to standard output
```

| Exit code | When |
| --- | --- |
| `0` | All is well |
| `1` | `--check` found something to format, or a file could not be read, written or compiled |
| `2` | A wrong invocation: unknown option, missing path, `--stdout` not for a single file |

A file with a syntax error is not changed: Udav [explains the error](/Udav/en/tools/errors/) and formats the other files.

## Style

The style is set by `.editorconfig` files: they are read from the folder of the file upwards to the one that has `root = true`, and closer ones win. The sections `[*]`, `[**]`, `[*.udav]` and `[*.{udav,py}]` apply; others are skipped, and so are unknown values. For standard input the settings of the current folder are used.

```ini
root = true

[*.udav]
indent_size = 2
```

| Key | Default | Other values |
| --- | --- | --- |
| `indent_style` | `space` | `tab` |
| `indent_size` | `4` | a number, or `tab` to take `tab_width` |
| `tab_width` | `4` | a number; applies only with `indent_size = tab` |
| `end_of_line` | `lf` | `crlf` |
| `insert_final_newline` | `true` | `false` |
| `trim_trailing_whitespace` | `true` | `false` (keeps spaces at the end of comments) |

## Line endings in Git

Git on Windows with `core.autocrlf` gives files CRLF line endings, while the formatter writes LF by default, so `--check` lists all such files. Add a line to `.gitattributes` and get the files from Git again or format them:

```text
*.udav text eol=lf
```

The other way is `end_of_line = crlf` in `.editorconfig`, if the files should have CRLF everywhere.

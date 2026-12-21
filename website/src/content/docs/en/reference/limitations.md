---
title: Known limitations
description: Quirks of the Udav compiler worth knowing about.
---

This is the compiler's current behaviour, not rules of the language. Some of it will probably be fixed.

## F-strings

The compiler does not skip the contents of f-strings, so:

- Ukrainian words inside an f-string that match a keyword **are translated**. For example `f"Ви не виграли {а}"` becomes `f"Ви not виграли {а}"`. The trap most often catches `не`, `та`, `до`, `як`, `від`, `або`, `для`.
- Code **after** an f-string on the same line is not translated.

Ordinary quoted strings are left alone. Join the text instead of using an f-string:

```udav
друк("You did not win " + рядок(а))
```

## Running on Windows

Without `-b`, on Windows the compiler passes the code to `python -c "..."`, and the Windows shell cuts the command at the first line break. A program with several lines therefore runs nothing. Save the code and run it separately:

```bash
udav example.udav -o example -b
python example.py
```

## English Python names

Only the words in the [table](../keywords/) are translated. Methods, built-in functions and modules stay English: `len`, `sorted`, `open`, `append`, `random`.

## Reserved words

The words in the table cannot be used as names. They are also replaced inside names joined by `_`: `до_кінця` becomes `in_кінця` in the generated Python. The program still works, but Python messages show the changed name.

## Case

Words are matched exactly: `друк` is translated, `Друк` is not.

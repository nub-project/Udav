---
title: How it works
description: Udav replaces Ukrainian keywords with Python ones and runs the result.
---

Udav has no runtime of its own. It splits a file into tokens with Python's own `tokenize` module, replaces the Ukrainian keywords with English ones, compiles the result and runs it in the current Python.

```udav
якщо а > 0:
    друкуй("positive")
інакше:
    друкуй("not positive")
```

becomes

```python
if а > 0:
    друкуй("positive")
else:
    друкуй("not positive")
```

`друкуй` stays where it is: [built-in names](../../reference/keywords/) are not replaced, the module gets them as second names (`друкуй = print`).

## Replacement rules

- Only whole names from the [table](../../reference/keywords/) are replaced: `до_кінця` stays one name.
- Strings and comments are not changed. Code inside `{}` in f-strings is translated.
- Anything not in the table goes to Python unchanged: `sorted`, `open`, `append`, module names, your variables.
- The translation has the same number of lines, numbered as in the original.

## What follows from this

- All standard library modules and Python packages are available, but their names are English: `підключи random`, `random.randint(1, 100)`.
- Runtime errors are reported in Ukrainian: the traceback quotes your lines from the `.udav` file and marks the failing spot with `^`. Common exceptions such as `NameError` or `ZeroDivisionError` are explained; other messages stay as Python gives them.
- Syntax errors also quote your line and mark the spot with `^`, both when running and with `--check`. A missing `:`, an unclosed bracket or quote and wrong indentation are explained in Ukrainian. See [errors](../../tools/errors/) for sample messages.

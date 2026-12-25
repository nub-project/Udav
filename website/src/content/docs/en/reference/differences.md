---
title: Differences from Python
description: How Udav differs from Python and what they share.
---

Udav is Python with Ukrainian words. Values, types, indentation, exceptions, the standard library and pip packages are the same, and ordinary Python runs the program. The differences are collected here.

## Words

- The [keywords](/Udav/en/reference/keywords/) have Ukrainian counterparts, and those are reserved: a variable cannot be called `клас` or `серед`.
- The English keywords work too and can be mixed with the Ukrainian ones.
- `друкуй`, `довжина` and the other built-in names are second names of the same functions: `друкуй це print` gives `правда`. Your own variable or attribute with such a name takes precedence.
- `обери` and `випадок` are keywords only at the start of a line ending in `:`, and `тест` only in `*.test.udav` files.

```udav run
друкуй(друкуй це print)
for число in діапазон(2):
    якщо число:
        print(правда, None)
```

```text
True
True None
```

Values are printed as in Python: `True`, `None`, not `правда`, `нічого`.

## Errors

A traceback shows your Ukrainian lines, and [common errors](/Udav/en/tools/errors/) are explained in Ukrainian. Exception names, type names in `type()` and the text of a caught exception stay English.

## Files and modules

- Programs have the `.udav` extension and are run with the [`udav`](/Udav/en/tools/running/) command.
- `.udav` and `.py` import each other; Python needs `import udav` first.
- No `.pyc` is written for `.udav`.
- Source files, input and output are always UTF-8, regardless of system settings.

## Tools

Udav itself has [tests](/Udav/en/tools/testing/) with `тест "назва":` blocks, a [formatter](/Udav/en/tools/format/) and [conversion into Python and back](/Udav/en/tools/convert/). A converted program does not need Udav.

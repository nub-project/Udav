---
title: How Udav works
description: An overview of the language, the basic rules of writing and the translation into Python.
---

Udav is Python with Ukrainian keywords. **Keywords** are the words the language itself is made of: `якщо` (`if`), `для` (`for`), `функція` (`def`). This section describes the language starting from the simplest:

1. [Values and types](/Udav/en/language/values-and-types/)
2. [Operators](/Udav/en/language/operators/)
3. [Strings](/Udav/en/language/strings/)
4. [Control flow](/Udav/en/language/control-flow/)
5. [Functions](/Udav/en/language/functions/)
6. [Collections](/Udav/en/language/collections/)
7. [Classes](/Udav/en/language/classes/)
8. [Modules](/Udav/en/language/modules/)
9. [Exceptions](/Udav/en/language/exceptions/)

## Three rules of writing

1. Each command starts on a new line.
2. **Indentation** matters. A line ending in a colon opens a **block**: the following indented lines (four spaces) belong to it.
3. Case matters: `вік` ("age") and `Вік` are different names.

The program below prints "Not an adult yet" and "Years left:" for an age under 18, then "The end":

```udav run
вік = 12

якщо вік < 18:
    # a comment: Udav skips it
    друкуй("Ще не повноліття")
    друкуй("Лишилося років:", 18 - вік)
друкуй("Кінець")
```

```text
Ще не повноліття
Лишилося років: 6
Кінець
```

## What is in Ukrainian and what is not

The [keywords](/Udav/en/reference/keywords/) and eight built-in functions and types are written in Ukrainian: `друкуй`, `запитай`, `ціле`, `дійсне`, `рядок`, `список`, `діапазон`, `довжина`.

Everything else stays as in Python and has English names: other functions (`sum`, `sorted`, `open`), actions of values (`append`, `split`), modules (`math`, `random`) and the names of errors (`ValueError`). Write your own names in any language you like. The English keywords work too.

## How it is executed

Udav has no runtime of its own. It reads a file with the same tools Python does, replaces the Ukrainian keywords with the English ones, and Python executes the result. For example, this code (which says whether `а` is positive):

```udav
якщо а > 0:
    друкуй("додатне")
інакше:
    друкуй("не додатне")
```

becomes:

```python
if а > 0:
    друкуй("додатне")
else:
    друкуй("не додатне")
```

`друкуй` stays in place, because it is a second name of the function `print`.

- Only whole words are replaced: `до_кінця` ("to the end") stays one name.
- Strings and comments are not changed. The exception: code inside `{}` of f-strings is translated.
- Line numbers match, so [error messages](/Udav/en/tools/errors/) show your code.
- All modules of the standard library and Python packages are available.

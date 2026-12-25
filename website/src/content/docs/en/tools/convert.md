---
title: Converting between Udav and Python
description: How to turn a .udav file into plain Python and back.
---

`udav input -o output` converts one file. The extensions decide the direction: `.udav` into `.py` or `.py` into `.udav`. Only words and names are replaced, while comments, strings (except the code in `{}` of f-strings) and formatting are kept.

## From Udav to Python

`кошик.udav` (a cart class with its own attribute named `список`):

```udav title="кошик.udav"
клас Кошик:
    функція __init__(своє):
        своє.список = []

    функція додай(своє, назва):
        своє.список.append(назва)  # власний атрибут


кошик = Кошик()
кошик.додай("яблуко")
друкуй(довжина(кошик.список), кошик.список)
```

```bash run
udav кошик.udav -o кошик.py
```

`кошик.py`:

```python title="кошик.py" result
class Кошик:
    def __init__(self):
        self.список = []

    def додай(self, назва):
        self.список.append(назва)  # власний атрибут


кошик = Кошик()
кошик.додай("яблуко")
print(len(кошик.список), кошик.список)
```

This is an ordinary program that does not need Udav: `python кошик.py` prints `1 ['яблуко']`.

## From Python to Udav

`оцінки.py` ("grades"):

```python title="оцінки.py"
def average(grades):
    # An empty list has no average
    if not grades:
        return None
    return sum(grades) / len(grades)


print("Average:", average([10, 11, 12]))
```

```bash run
udav оцінки.py -o оцінки.udav
```

`оцінки.udav`:

```udav title="оцінки.udav" result
функція average(grades):
    # An empty list has no average
    якщо не grades:
        поверни нічого
    поверни sum(grades) / довжина(grades)


друкуй("Average:", average([10, 11, 12]))
```

## What gets renamed

- Keywords. `match` and `case` (`обери`, `випадок`) only when the logical line ends in `:`, so `case 2: pass` on one line stays as it is.
- [Built-in names](/Udav/en/reference/keywords/) only where they really mean the built-in function. Your own variables, attributes and keyword arguments stay: above, `своє.список` did not become `self.list`.
- `своє` and `self` are replaced with each other. If the file already has the new name (for example both `своє` and `self`), there is no replacement.
- If a Python file has `from module import *`, built-in names stay English: such an import might have replaced them.

## When the conversion refuses

Udav does not write the file if the conversion would change the meaning of the program; instead it prints the names and line numbers.

Conversion into Udav refuses if the Python file has a name that coincides with any Udav word: a keyword, a built-in name (for example `список`) or `своє`. This applies to attributes and keyword arguments too, but not to strings and comments. For the file `mean.py`:

```python title="mean.py"
серед = 2.5
print(серед)
```

```bash run error
udav mean.py -o mean.udav
```

```text
udav: mean.py: у файлі є назви, що є словами Udav:
  серед (рядки: 1, 2)
```

The message says "the file has names that are Udav words", followed by the line numbers (`рядки`).

In the opposite direction it refuses when a built-in function cannot be named in English because that name is taken. For the file `a.udav`:

```udav title="a.udav"
list = [1, 2]
друкуй(список(list))
```

```bash run error
udav a.udav -o a.py
```

```text
udav: a.udav: у Python ці назви тут означають не вбудовані функції:
  список → list (рядки: 2)
```

The message says "in Python these names would not mean the built-in functions here". Rename your variable and convert again.

## Running

An existing output file is overwritten without asking. Each module is converted by a separate command. [Test files](/Udav/en/tools/testing/) `*.test.udav` are not converted.

| Exit code | When |
| --- | --- |
| `0` | The file was converted |
| `1` | The conversion refused, the file has a syntax error, or it could not be read or written |
| `2` | A wrong invocation: a test file, or a `.py` not into `.udav` |

If `-o` follows a `.udav` file and the output does not end in `.py`, it is not a conversion: the program is run and receives these arguments.

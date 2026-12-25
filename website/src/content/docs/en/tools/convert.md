---
title: Converting between Udav and Python
description: How to turn a .udav file into plain Python and back.
---

`python tools/udav.py input -o output` translates one file. The extensions give the direction: `.udav` to `.py` or `.py` to `.udav`. Only words and names are replaced, while comments, strings (except code inside `{}` in f-strings) and formatting are kept.

## From Udav to Python

`кошик.udav` (a basket that keeps a `список`, a list, and adds an apple to it):

```udav
клас Кошик:
    функція __init__(своє):
        своє.список = []

    функція додай(своє, назва):
        своє.список.append(назва)  # власний атрибут


кошик = Кошик()
кошик.додай("яблуко")
друкуй(довжина(кошик.список), кошик.список)
```

```bash
python tools/udav.py кошик.udav -o кошик.py
```

`кошик.py`:

```python
class Кошик:
    def __init__(self):
        self.список = []

    def додай(self, назва):
        self.список.append(назва)  # власний атрибут


кошик = Кошик()
кошик.додай("яблуко")
print(len(кошик.список), кошик.список)
```

It is an ordinary program that does not need Udav: `python кошик.py` prints `1 ['яблуко']`.

## From Python to Udav

`оцінки.py` (grades):

```python
def average(grades):
    # An empty list has no average
    if not grades:
        return None
    return sum(grades) / len(grades)


print("Average:", average([10, 11, 12]))
```

```bash
python tools/udav.py оцінки.py -o оцінки.udav
```

`оцінки.udav`:

```udav
функція average(grades):
    # An empty list has no average
    якщо не grades:
        поверни нічого
    поверни sum(grades) / довжина(grades)


друкуй("Average:", average([10, 11, 12]))
```

## What is renamed

- Keywords. `match` and `case` (`обери`, `випадок`) only when the logical line ends in `:`, so a one-line `case 2: pass` stays as it is.
- [Built-in names](../../reference/keywords/), only where they really mean the built-in function. Your own variables, attributes and keyword arguments stay: above, `своє.список` did not become `self.list`.
- `своє` and `self` replace each other. If the file already has the new name (both `своє` and `self`, say), nothing is replaced.
- If a Python file has `from module import *`, built-in names stay English: such an import may have replaced them.

## When conversion is refused

Udav writes no file if the translation would change the meaning of the program. It prints the names and line numbers instead.

Conversion to Udav is refused when the Python file has a name equal to any Udav word: a keyword, a built-in name (`список`, say) or `своє`. This includes attributes and keyword arguments, but not strings and comments. For the file `mean.py` (`серед` is the Udav word for `in`):

```python
серед = 2.5
print(серед)
```

```text
udav: mean.py: у файлі є назви, що є словами Udav:
  серед (рядки: 1, 2)
```

The message says that the file has names that are Udav words; `рядки` means lines.

In the other direction conversion is refused when a built-in function cannot be called by its English name because that name is taken. For the file `a.udav`:

```udav
list = [1, 2]
друкуй(список(list))
```

```text
udav: a.udav: у Python ці назви тут означають не вбудовані функції:
  список → list (рядки: 2)
```

The message says that in Python these names would not mean the built-in functions here. Rename your variable and convert again.

## Running

An existing output file is overwritten without asking. Each module takes its own command. [Test files](../testing/) `*.test.udav` are not converted.

| Exit code | When |
| --- | --- |
| `0` | The file was converted |
| `1` | Conversion was refused, the file has a syntax error, or it could not be read or written |
| `2` | A wrong invocation: a test file, or `.py` to something other than `.udav` |

When `-o` follows a `.udav` file and the output does not end in `.py`, it is not a conversion: the program runs and gets these arguments.

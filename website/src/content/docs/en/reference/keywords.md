---
title: Keywords
description: The complete table mapping Ukrainian Udav words to Python.
---

Words are case-sensitive and written in lowercase. Anything not in the tables stays as in Python: exception names, `open`, `dict`, methods, modules. English keywords work too.

Keywords are reserved: you cannot use them as names.

## Control flow

| Udav | Python | Purpose |
| --- | --- | --- |
| `якщо` | `if` | Condition |
| `а_якщо` | `elif` | Extra condition |
| `інакше` | `else` | Otherwise |
| `для` | `for` | Iteration loop |
| `серед` | `in` | Membership, in a `для` loop |
| `поки` | `while` | Loop with a condition |
| `перерви` | `break` | Leave a loop |
| `далі` | `continue` | Next iteration |
| `пропусти` | `pass` | Empty block |

## Logic and values

| Udav | Python |
| --- | --- |
| `правда` | `True` |
| `неправда` | `False` |
| `нічого` | `None` |
| `та` | `and` |
| `або` | `or` |
| `не` | `not` |
| `це` | `is` |

## Functions and classes

| Udav | Python | Purpose |
| --- | --- | --- |
| `функція` | `def` | Declare a function |
| `поверни` | `return` | Return a value |
| `лямбда` | `lambda` | Anonymous function |
| `клас` | `class` | Declare a class |
| `видай` | `yield` | Generator |
| `глобально` | `global` | Global variable |
| `зовнішня` | `nonlocal` | Variable of an outer function |
| `асинхронна` | `async` | Asynchronous function |
| `дочекайся` | `await` | Wait in asynchronous code |

## Exceptions and resources

| Udav | Python |
| --- | --- |
| `спробуй` | `try` |
| `перехопи` | `except` |
| `наприкінці` | `finally` |
| `кинь` | `raise` |
| `переконайся` | `assert` |
| `маючи` | `with` |
| `видали` | `del` |

## Modules

| Udav | Python |
| --- | --- |
| `підключи` | `import` |
| `із` | `from` |
| `як` | `as` |

## Soft keywords

They are keywords only at the start of a line that ends with `:`. Elsewhere they are ordinary names. `_` in `випадок _:` stays as is.

| Udav | Python |
| --- | --- |
| `обери` | `match` |
| `випадок` | `case` |

`тест "назва":` declares a test and is a keyword only in `*.test.udav` files (see [tests](../../tools/testing/)).

## Built-in names

These are not keywords but second names for Python functions, available in every `.udav` module. Your own variable of the same name takes precedence.

| Udav | Python |
| --- | --- |
| `друкуй` | `print` |
| `запитай` | `input` |
| `ціле` | `int` |
| `дійсне` | `float` |
| `рядок` | `str` |
| `діапазон` | `range` |
| `довжина` | `len` |
| `список` | `list` |

## `своє`

Written instead of `self` by convention. Like `self` in Python it is not a keyword, and Udav does not replace it when running a program. Only [conversion between Udav and Python](../../tools/convert/) does.


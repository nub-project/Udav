---
title: Keywords
description: The full table of Udav words and their Python counterparts.
---

The words are case-sensitive and written in lower case. Everything that is not in the tables stays as in Python: exception names, `open`, `dict`, methods, modules. The English keywords work too.

Keywords are reserved: they cannot be used as names.

## Control flow

| Udav | Python | Purpose |
| --- | --- | --- |
| `якщо` | `if` | Condition |
| `а_якщо` | `elif` | Additional condition |
| `інакше` | `else` | Otherwise |
| `для` | `for` | Loop over items |
| `серед` | `in` | Membership, in a `для` loop |
| `поки` | `while` | Loop with a condition |
| `перерви` | `break` | Leave the loop |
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
| `функція` | `def` | Function declaration |
| `поверни` | `return` | Return a value |
| `лямбда` | `lambda` | Unnamed function |
| `клас` | `class` | Class declaration |
| `видай` | `yield` | Generator |
| `глобально` | `global` | Global variable |
| `зовнішня` | `nonlocal` | Variable of an outer function |
| `асинхронна` | `async` | Asynchronous function |
| `дочекайся` | `await` | Waiting in asynchronous code |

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

They are keywords only at the start of a line ending in `:`. Elsewhere they are ordinary names. `_` in `випадок _:` stays as it is.

| Udav | Python |
| --- | --- |
| `обери` | `match` |
| `випадок` | `case` |

`тест "назва":` declares a test and is a keyword only in `*.test.udav` files (see [tests](/Udav/en/tools/testing/)).

## Built-in names

These are not keywords but second names of Python functions, available in every `.udav` module. Your own variable with such a name takes precedence.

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

Written instead of `self` by convention. Like `self` in Python, it is not a keyword, and Udav does not replace it when running. Only [conversion between Udav and Python](/Udav/en/tools/convert/) replaces it.

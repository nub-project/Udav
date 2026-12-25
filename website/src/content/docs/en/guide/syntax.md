---
title: Syntax
description: Variables, conditions, loops, functions, classes and modules in Udav.
---

The syntax is Python with the keywords replaced by Ukrainian ones. The full list of words is in the [reference](../../reference/keywords/). Indent with spaces, as in Python.

## Comments

```udav
# This is a comment
```

## Output

```udav
друкуй("Hello, World!")
друкуй("Number:", 10)
```

## Variables

There is no declaration keyword; a variable is created by assignment.

```udav
ціла = 10
дійсна = 10.5
текст = "String"
логічна = правда
порожня = нічого
```

`ціле()`, `дійсне()`, `рядок()` and `список()` convert a value to `int`, `float`, `str` and `list`.

## Input

`запитай()` reads a string. For a number, wrap it in `ціле` or `дійсне`.

```udav
назва = запитай("What is your name? ")
вік = ціле(запитай("How old are you? "))
```

## Lists

```udav
числа = [0, 1]
слова = ["hello", "world"]
логічні = [правда, правда, неправда]

числа.append(2)
друкуй(довжина(числа))
```

Methods and built-in functions that are not in the [table](../../reference/keywords/) keep their English names: `append`, `sorted`, `open`.

## Operators

| Group | Operators |
| --- | --- |
| Arithmetic | `+` `-` `*` `/` `//` `%` `**` |
| Comparison | `==` `!=` `<` `>` `<=` `>=` |
| Logic | `та` (and), `або` (or), `не` (not) |
| Other | `серед` (in), `це` (is) |

## Conditions

```udav
якщо а < 5:
    друкуй("less than 5")
а_якщо а > 5 та а < 8:
    друкуй("between 5 and 8")
інакше:
    друкуй("8 or more")
```

## Loops

The `для` loop iterates over values: `серед` here is `in`.

```udav
для і серед діапазон(3):
    друкуй(і)

для слово серед ["hello", "world"]:
    друкуй(слово)
```

The `поки` loop runs while the condition is true. `перерви` leaves the loop, `далі` jumps to the next step.

```udav
лічильник = 0
поки лічильник < 10:
    лічильник += 1
    якщо лічильник == 2:
        далі
    якщо лічильник == 5:
        перерви
    друкуй(лічильник)
```

## Pattern matching

`обери` is `match` and `випадок` is `case`. They are keywords only at the start of a line that ends with `:`, so elsewhere they are ordinary names.

```udav
команда = "stop"

обери команда:
    випадок "start":
        друкуй("Starting")
    випадок "stop":
        друкуй("Stopping")
    випадок _:
        друкуй("Unknown command")
```

## Functions

```udav
функція додати(а, б=2):
    поверни а + б

друкуй(додати(1))
```

An anonymous function is made with `лямбда`:

```udav
квадрат = лямбда х: х * х
друкуй(квадрат(4))
```

## Classes

Instead of `self` you write `своє`. The constructor is called `__init__`, as in Python.

```udav
клас Тварина:
    функція __init__(своє, прізвисько):
        своє.прізвисько = прізвисько

    функція голос(своє):
        кинь NotImplementedError("Implement this in subclasses")

клас Собака(Тварина):
    функція голос(своє):
        поверни "Woof!"

пес = Собака("Lord")
друкуй(пес.прізвисько, пес.голос())
```

## Exceptions

```udav
спробуй:
    результат = 1 / 0
перехопи ZeroDivisionError як помилка:
    друкуй("division by zero")
наприкінці:
    друкуй("the end")
```

`кинь` raises an exception, `переконайся` checks a condition.

## Modules

```udav
підключи random
із math підключи sqrt
підключи datetime як дт

друкуй(random.randint(1, 100))
друкуй(sqrt(16))
```

## Your own modules

`.udav` files and package folders are imported like Python modules, relative imports included: `із . підключи помічник`. If `привітання.udav` sits next to the program:

```udav
# привітання.udav
функція привітати(прізвисько):
    друкуй(f"Hello, {прізвисько}!")
```

then the program says:

```udav
із привітання підключи привітати

привітати("User")
```

Python code can import `.udav` modules too, after `import udav`. When `m.py` and `m.udav` sit side by side, `m.py` wins.

## Files

`маючи` is `with`:

```udav
маючи open("out.txt", "w") як ф:
    ф.write("hello")
```

Next: [example programs](../examples/).

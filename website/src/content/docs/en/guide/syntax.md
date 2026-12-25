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
друк("Hello, World!")
друк("Number:", 10)
```

## Variables

There is no declaration keyword; a variable is created by assignment.

```udav
ціла = 10
дійсна = 10.5
текст = "String"
логічна = правда
порожня = ніщо
```

`ціле()`, `дійсне()` and `рядок()` convert a value to `int`, `float` and `str`.

## Input

`ввід()` reads a string. For a number, wrap it in `ціле` or `дійсне`.

```udav
назва = ввід("What is your name? ")
вік = ціле(ввід("How old are you? "))
```

## Lists

```udav
числа = [0, 1]
слова = ["hello", "world"]
логічні = [правда, правда, брехня]

числа.append(2)
друк(len(числа))
```

Python methods and built-in functions keep their English names: `append`, `len`, `sorted`.

## Operators

| Group | Operators |
| --- | --- |
| Arithmetic | `+` `-` `*` `/` `//` `%` `**` |
| Comparison | `==` `!=` `<` `>` `<=` `>=` |
| Logic | `та` (and), `або` (or), `не` (not) |
| Other | `до` (in), `існує` (is) |

## Conditions

```udav
якщо а < 5:
    друк("less than 5")
інакшеЯкщо а > 5 та а < 8:
    друк("between 5 and 8")
інакше:
    друк("8 or more")
```

## Loops

The `для` loop iterates over values: `до` here is `in`.

```udav
для і до діапазон(3):
    друк(і)

для слово до ["hello", "world"]:
    друк(слово)
```

The `поки` loop runs while the condition is true. `зупинити` leaves the loop, `продовжити` jumps to the next step.

```udav
лічильник = 0
поки лічильник < 10:
    лічильник += 1
    якщо лічильник == 2:
        продовжити
    якщо лічильник == 5:
        зупинити
    друк(лічильник)
```

## Functions

```udav
функція додати(а, б=2):
    повернути а + б

друк(додати(1))
```

An anonymous function is made with `лямбда`:

```udav
квадрат = лямбда х: х * х
друк(квадрат(4))
```

## Classes

Instead of `self` you write `своє`. The constructor is called `__init__`, as in Python.

```udav
клас Тварина:
    функція __init__(своє, прізвисько):
        своє.прізвисько = прізвисько

    функція голос(своє):
        викинути NotImplementedError("Implement this in subclasses")

клас Собака(Тварина):
    функція голос(своє):
        повернути "Woof!"

пес = Собака("Lord")
друк(пес.прізвисько, пес.голос())
```

## Exceptions

```udav
спробувати:
    результат = 1 / 0
окрім ZeroDivisionError як помилка:
    друк("division by zero")
нарешті:
    друк("the end")
```

`викинути` raises an exception, `ствердити` checks a condition.

## Modules

```udav
отримати random
від math отримати sqrt
отримати datetime як дт

друк(random.randint(1, 100))
друк(sqrt(16))
```

## Files

`застосовуючи` is `with`:

```udav
застосовуючи open("out.txt", "w") як ф:
    ф.write("hello")
```

Next: [example programs](../examples/).

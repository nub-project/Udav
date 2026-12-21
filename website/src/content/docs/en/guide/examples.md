---
title: Example programs
description: Ready-made Udav programs, from a greeting to classes.
---

Save the code to a `.udav` file and run `udav file.udav`.

## Square of a number

```udav
а = ціле(ввід("Enter a number: "))
друк(а * а)
```

## A greeting with a function

```udav
функція привітання(прізвисько):
    друк("Hello, " + прізвисько + "!")

привітання("User")
```

## Condition and loop

```udav
а = ціле(ввід("Enter a number: "))

якщо а > 0:
    лічильник = 0
    поки лічильник <= а:
        друк("Hello, World!")
        лічильник += 1
інакше:
    друк("Enter a positive number")
```

## Guess the number

The user chooses the number of attempts. The random number comes from the `random` module of the Python standard library.

```udav
отримати random

функція гра(кількість_спроб, випадкове_число):
    для спроба до діапазон(кількість_спроб):
        користувацьке_число = ціле(ввід("Enter a number from 1 to 10: "))
        якщо користувацьке_число < випадкове_число:
            друк("The number is higher")
        інакшеЯкщо користувацьке_число > випадкове_число:
            друк("The number is lower")
        інакше:
            друк("You won!")
            повернути 0
    друк("You lost")
    друк("The number was: " + рядок(випадкове_число))

випадкове_число = random.randrange(1, 10)
кількість_спроб = ціле(ввід("How many attempts: "))
гра(кількість_спроб, випадкове_число)
```

The text is joined with `+` and `рядок()` instead of an f-string: f-strings have a [quirk](../../reference/limitations/).

## Classes

```udav
клас Тварина:
    функція __init__(своє, прізвисько, вік):
        своє.прізвисько = прізвисько
        своє.вік = вік

    функція голос(своє):
        викинути NotImplementedError("Implement this in subclasses")


клас Собака(Тварина):
    функція голос(своє):
        повернути "Woof!"


клас Кіт(Тварина):
    функція голос(своє):
        повернути "Meow!"


пес = Собака("Lord", 3)
кішка = Кіт("Fluffy", 2)

друк(пес.прізвисько + " says: " + пес.голос())
друк(кішка.прізвисько + " says: " + кішка.голос())
```

---
title: Example programs
description: Ready-made Udav programs, from a greeting to classes.
---

Save the code to a `.udav` file and run `python tools/udav.py file.udav` from the repository root.

## Square of a number

```udav
а = ціле(запитай("Enter a number: "))
друкуй(а * а)
```

## A greeting with a function

```udav
функція привітання(прізвисько):
    друкуй("Hello, " + прізвисько + "!")

привітання("User")
```

## Condition and loop

```udav
а = ціле(запитай("Enter a number: "))

якщо а > 0:
    лічильник = 0
    поки лічильник <= а:
        друкуй("Hello, World!")
        лічильник += 1
інакше:
    друкуй("Enter a positive number")
```

## Guess the number

The user chooses the number of attempts. The random number comes from the `random` module of the Python standard library.

```udav
підключи random

функція гра(кількість_спроб, випадкове_число):
    для спроба серед діапазон(кількість_спроб):
        користувацьке_число = ціле(запитай("Enter a number from 1 to 10: "))
        якщо користувацьке_число < випадкове_число:
            друкуй("The number is higher")
        а_якщо користувацьке_число > випадкове_число:
            друкуй("The number is lower")
        інакше:
            друкуй("You won!")
            поверни 0
    друкуй("You lost")
    друкуй(f"The number was: {випадкове_число}")

випадкове_число = random.randint(1, 10)
кількість_спроб = ціле(запитай("How many attempts: "))
гра(кількість_спроб, випадкове_число)
```

## Classes

```udav
клас Тварина:
    функція __init__(своє, прізвисько, вік):
        своє.прізвисько = прізвисько
        своє.вік = вік

    функція голос(своє):
        кинь NotImplementedError("Implement this in subclasses")


клас Собака(Тварина):
    функція голос(своє):
        поверни "Woof!"


клас Кіт(Тварина):
    функція голос(своє):
        поверни "Meow!"


пес = Собака("Lord", 3)
кішка = Кіт("Fluffy", 2)

друкуй(пес.прізвисько + " says: " + пес.голос())
друкуй(кішка.прізвисько + " says: " + кішка.голос())
```

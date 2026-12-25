---
title: Functions
description: Declaring functions, arguments, scopes, lambdas and generators.
---

A **function** is a named piece of program. It is written once and called as many times as you like. The function below greets the person whose nickname it gets:

```udav run
функція привітати(прізвисько):
    друкуй(f"Привіт, {прізвисько}!")

привітати("Оля")
привітати("Ігор")
```

```text
Привіт, Оля!
Привіт, Ігор!
```

`прізвисько` in the parentheses is a **parameter**: a variable that receives an **argument**, the value passed, when the function is called. A function has to be declared before it is called.

## Returning a value

`поверни` (`return`) ends the function and gives back a result. A function without `поверни` gives back `нічого`. `площа` means "area".

```udav run
функція площа(ширина, висота):
    поверни ширина * висота

друкуй(площа(3, 4) + площа(2, 2))
```

```text
16
```

Several values are returned separated by commas and received into several variables. The function returns the smallest and the largest number:

```udav run
функція крайні(числа):
    поверни min(числа), max(числа)

найменше, найбільше = крайні([5, 2, 9])
друкуй(найменше, найбільше)
```

```text
2 9
```

## Arguments

A parameter may have a default value. An argument can be passed by name. `*` before a parameter collects the remaining arguments. The function orders a drink (`напій`) with sugar (`цукор`) and extras (`добавки`): tea, coffee with milk and cinnamon, juice.

```udav run
функція замовити(напій, цукор=1, *добавки):
    друкуй(напій, цукор, добавки)

замовити("чай")
замовити("кава", 2, "молоко", "кориця")
замовити(цукор=0, напій="сік")
```

```text
чай 1 ()
кава 2 ('молоко', 'кориця')
сік 0 ()
```

A default value is evaluated only once, so do not use an empty list as one: write `нічого` and create the list inside the function.

## Where variables are visible

A variable created in a function exists only in it. Outer variables can be read, but to assign them a new value you need `глобально` (`global`, a variable of the whole program) or `зовнішня` (`nonlocal`, a variable of the function inside which this one is declared). `виклики` means "calls", `лічильник` "counter".

```udav run
виклики = 0

функція порахувати():
    глобально виклики
    виклики += 1

порахувати()
порахувати()
друкуй(виклики)

функція лічильник():
    значення = 0

    функція крок():
        зовнішня значення
        значення += 1
        поверни значення

    поверни крок

наступний = лічильник()
друкуй(наступний(), наступний(), наступний())
```

```text
2
1 2 3
```

## A function as a value and `лямбда`

A function can be passed to another function. `лямбда` (`lambda`) creates a short unnamed function from one expression. The list holds the words "banana", "kiwi" and "apple", sorted by length:

```udav run
квадрат = лямбда х: х * х
друкуй(квадрат(4))

слова = ["банан", "ківі", "яблуко"]
друкуй(sorted(слова, key=лямбда слово: довжина(слово)))
друкуй(sorted(слова, key=довжина, reverse=правда))
```

```text
16
['ківі', 'банан', 'яблуко']
['яблуко', 'банан', 'ківі']
```

## Describing a function

A string at the start of a function is its description; the `help` function shows it. This one says "Returns the number multiplied by two."

```udav run
функція подвоїти(число):
    """Повертає число, помножене на два."""
    поверни число * 2

друкуй(подвоїти.__doc__)
```

```text
Повертає число, помножене на два.
```

## Generators

A function with `видай` (`yield`) gives values one at a time: it stops at `видай` and continues when the next one is asked for. `парні` means "even numbers".

```udav run
функція парні(межа):
    число = 0
    поки число < межа:
        видай число
        число += 2

для число серед парні(6):
    друкуй(число)
```

```text
0
2
4
```

## Asynchronous functions

An `асинхронна функція` (`async def`) can wait (`дочекайся`, `await`) for a slow action without stopping other such functions. You will need this for network programs; the `asyncio` module runs them. Two drinks are brewed at once, and each is reported "ready" when done:

```udav run
підключи asyncio

асинхронна функція зварити(напій, секунди):
    дочекайся asyncio.sleep(секунди)
    друкуй(напій, "готовий")

асинхронна функція головна():
    дочекайся asyncio.gather(зварити("Узвар", 0.2), зварити("Чай", 0.1))

asyncio.run(головна())
```

```text
Чай готовий
Узвар готовий
```

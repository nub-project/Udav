---
title: Control flow
description: Conditions, loops and pattern matching.
---

Usually commands run one after another. **Conditions** let you skip something, and **loops** repeat it.

## Conditions

`якщо` (`if`) runs its block when the condition is true. `а_якщо` (`elif`) checks the next condition, `інакше` (`else`) runs when none fitted. The grade below is rated "excellent", "good" or "needs revision":

```udav run
оцінка = 8

якщо оцінка >= 10:
    друкуй("відмінно")
а_якщо оцінка >= 7:
    друкуй("добре")
інакше:
    друкуй("треба повторити")
```

```text
добре
```

The colon at the end and the indentation of the following lines are required. If a block is empty for now, write `пропусти` (`pass`) in it.

Any value can be a condition. `неправда`, `нічого`, `0`, an empty string and an empty collection count as false; everything else is true. `кошик` means "cart":

```udav run
кошик = []

якщо не кошик:
    друкуй("Кошик порожній")
```

```text
Кошик порожній
```

## The `поки` loop

`поки` (`while`) repeats its block while the condition is true.

```udav run
лічильник = 3
поки лічильник > 0:
    друкуй(лічильник)
    лічильник -= 1
друкуй("Старт!")
```

```text
3
2
1
Старт!
```

If the condition never becomes false, the program does not stop. You can interrupt it with Ctrl+C.

## The `для` loop

`для` (`for`) takes in turn each item of a [collection](/Udav/en/language/collections/) or each character of a string. `серед` here means "from". The list holds an apple and a pear; `ні` means "no".

```udav run
для фрукт серед ["яблуко", "груша"]:
    друкуй(фрукт)

для літера серед "ні":
    друкуй(літера)
```

```text
яблуко
груша
н
і
```

## `діапазон`

`діапазон` (`range`) gives numbers in order. The end number is not included.

```udav run
друкуй(список(діапазон(5)))
друкуй(список(діапазон(2, 6)))
друкуй(список(діапазон(10, 0, -3)))

для і серед діапазон(1, 4):
    друкуй(f"{і} × {і} = {і * і}")
```

```text
[0, 1, 2, 3, 4]
[2, 3, 4, 5]
[10, 7, 4, 1]
1 × 1 = 1
2 × 2 = 4
3 × 3 = 9
```

## `перерви` and `далі`

`перерви` (`break`) leaves the loop, `далі` (`continue`) goes to the next step.

```udav run
для число серед діапазон(1, 10):
    якщо число % 2 == 0:
        далі
    якщо число > 5:
        перерви
    друкуй(число)
```

```text
1
3
5
```

A loop may have an `інакше` block: it runs if the loop reached the end without `перерви`. The example looks for an even number and prints "There are no even ones":

```udav run
для число серед [1, 3, 5]:
    якщо число % 2 == 0:
        друкуй("Є парне")
        перерви
інакше:
    друкуй("Парних немає")
```

```text
Парних немає
```

## `обери` and `випадок`

`обери` and `випадок` (`match` and `case`) compare a value with several patterns and run the first that fits. `|` means "or", `_` means "anything else". The function answers the commands "start", "stop" or "exit", and "go" with a direction (north); the last command is "sing":

```udav run
функція відповісти(команда):
    обери команда.split():
        випадок ["старт"]:
            поверни "Починаємо"
        випадок ["стоп" | "вихід"]:
            поверни "Зупиняємось"
        випадок ["іди", напрямок]:
            поверни f"Ідемо на {напрямок}"
        випадок _:
            поверни "Невідома команда"

друкуй(відповісти("старт"))
друкуй(відповісти("вихід"))
друкуй(відповісти("іди північ"))
друкуй(відповісти("співай"))
```

```text
Починаємо
Зупиняємось
Ідемо на північ
Невідома команда
```

The answers are "Starting", "Stopping", "Going north" and "Unknown command". `обери` and `випадок` are keywords only at the start of a line ending in `:`, so elsewhere they are ordinary names.

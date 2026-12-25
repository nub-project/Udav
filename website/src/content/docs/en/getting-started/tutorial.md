---
title: "Tutorial: tracking expenses"
description: A small program with a file, a dictionary, error handling, a module of its own and tests.
---

We will write a program that reads expenses from a file and shows how much money went on each category. We will do it in five steps. Before you begin, go through [the first program](/Udav/en/getting-started/first-program/).

Each step is a complete program: replace the contents of the file `витрати.udav` ("expenses") with it and run it with `udav витрати.udav`.

## 1. One expense

An expense has two parts: what the money was spent on and how much. We write it as one line of text, `їжа,120` ("food,120"), and learn to split it.

```udav run title="витрати.udav"
запис = "їжа,120"

частини = запис.split(",")
категорія = частини[0]
сума = ціле(частини[1])

друкуй(категорія)
друкуй(сума * 2)
```

```text
їжа
240
```

- `запис.split(",")` (`запис` means "record") cuts the text at the commas and gives a **list**: several values in order. The dot means "an action of this value": every string can `split`.
- `частини[0]` is the first item of the list, because counting starts at zero. `частини` means "parts", `категорія` "category", `сума` "amount".
- `ціле` makes a number from the text `"120"`, so `сума * 2` is `240` and not the text repeated.

## 2. Many expenses from a file

The records should be kept in a file. Next to the program create a file `витрати.txt` (the categories are food, transport, food and entertainment):

```text title="витрати.txt"
їжа,120
транспорт,40
їжа,85
розваги,200
```

```udav run title="витрати.udav"
маючи open("витрати.txt", encoding="utf-8") як файл:
    для запис серед файл:
        частини = запис.strip().split(",")
        друкуй(частини[0], "—", частини[1], "грн")
```

```text
їжа — 120 грн
транспорт — 40 грн
їжа — 85 грн
розваги — 200 грн
```

Each line of the output reads "category — amount грн", where `грн` is the hryvnia.

- `open` opens the file. `encoding="utf-8"` says how the letters are stored; without it you may get gibberish instead of Ukrainian text on Windows.
- `маючи ... як файл:` (`with ... as`) gives the open file the name `файл` and closes it when the block ends.
- `для запис серед файл:` (`for ... in`) is a **loop**: it takes the lines of the file one at a time and for each of them runs what is indented below.
- `strip()` removes the invisible end-of-line character.

Indentation (four spaces) is not decoration: it shows which commands belong to `маючи` or `для`.

## 3. Totals by category

To add up the amounts we need a **dictionary**: a set of "key — value" pairs. The key will be the category and the value its total.

```udav run title="витрати.udav"
підсумки = {}

маючи open("витрати.txt", encoding="utf-8") як файл:
    для запис серед файл:
        категорія, сума = запис.strip().split(",")
        підсумки[категорія] = підсумки.get(категорія, 0) + ціле(сума)

для категорія, разом серед підсумки.items():
    друкуй(f"{категорія}: {разом} грн")
```

```text
їжа: 205 грн
транспорт: 40 грн
розваги: 200 грн
```

- `{}` is an empty dictionary. `підсумки` means "totals".
- `категорія, сума = ...` puts the two parts into two variables.
- `підсумки.get(категорія, 0)` gives the amount collected so far, or `0` if there is no such category yet.
- `items()` gives pairs of a key and a value.
- `f"..."` is a string into which values can be inserted: the number appears in place of `{разом}` ("together").

## 4. Bad records

Add two broken lines to `витрати.txt`: `кава` ("coffee") without an amount and `таксі,багато` ("taxi,a lot"):

```text title="витрати.txt"
їжа,120
транспорт,40
їжа,85
розваги,200
кава
таксі,багато
```

The program from step 3 now stops with an error. We teach it to skip such records. While at it, we move the parsing of a line into a **function** of its own: a named piece of program that can be called many times.

```udav run title="витрати.udav"
функція розібрати(запис):
    частини = запис.strip().split(",")
    якщо довжина(частини) != 2:
        поверни нічого
    спробуй:
        поверни частини[0], ціле(частини[1])
    перехопи ValueError:
        поверни нічого


підсумки = {}

маючи open("витрати.txt", encoding="utf-8") як файл:
    для запис серед файл:
        витрата = розібрати(запис)
        якщо витрата це нічого:
            друкуй("Пропущено:", запис.strip())
            далі
        категорія, сума = витрата
        підсумки[категорія] = підсумки.get(категорія, 0) + сума

для категорія, разом серед підсумки.items():
    друкуй(f"{категорія}: {разом} грн")
```

```text
Пропущено: кава
Пропущено: таксі,багато
їжа: 205 грн
транспорт: 40 грн
розваги: 200 грн
```

The word `Пропущено` in the output means "Skipped".

- `функція розібрати(запис):` (`def`) declares a function named "parse", and `поверни` (`return`) gives back its result.
- `нічого` (`None`) means "there is no value".
- `якщо` (`if`) runs its block only when the condition is true. `!=` means "is not equal to".
- `ціле("багато")` raises the **exception** `ValueError`. `спробуй` and `перехопи` (`try` and `except`) catch it, so the program does not stop.
- `далі` (`continue`) goes straight to the next record.

## 5. A module of your own and tests

As a program grows, it is split into files. Move the function into a file `розбір.udav` ("parsing"). Such a file is called a **module**.

```udav title="розбір.udav"
функція розібрати(запис):
    частини = запис.strip().split(",")
    якщо довжина(частини) != 2:
        поверни нічого
    спробуй:
        поверни частини[0], ціле(частини[1])
    перехопи ValueError:
        поверни нічого
```

And import it in `витрати.udav`:

```udav run title="витрати.udav"
із розбір підключи розібрати

підсумки = {}

маючи open("витрати.txt", encoding="utf-8") як файл:
    для запис серед файл:
        витрата = розібрати(запис)
        якщо витрата це нічого:
            друкуй("Пропущено:", запис.strip())
            далі
        категорія, сума = витрата
        підсумки[категорія] = підсумки.get(категорія, 0) + сума

для категорія, разом серед підсумки.items():
    друкуй(f"{категорія}: {разом} грн")
```

```text
Пропущено: кава
Пропущено: таксі,багато
їжа: 205 грн
транспорт: 40 грн
розваги: 200 грн
```

Now the function can be checked on its own. A **test** is a small program that checks that the code gives the expected result. Tests are written in a file whose name ends in `.test.udav`, for example `розбір.test.udav`. The three tests below are called "reads the category and the amount", "rejects a line without an amount" and "rejects an amount in words":

```udav title="розбір.test.udav"
із розбір підключи розібрати

тест "читає категорію та суму":
    переконайся розібрати("їжа,120") == ("їжа", 120)

тест "відкидає рядок без суми":
    переконайся розібрати("кава") це нічого

тест "відкидає суму словами":
    переконайся розібрати("таксі,багато") це нічого
```

```bash run
udav test
```

```text
PASS читає категорію та суму
PASS відкидає рядок без суми
PASS відкидає суму словами
3 пройдено, 0 провалено
```

The last line reads "3 passed, 0 failed". `переконайся` (`assert`) is silent when the condition is true and stops the test when it is not.

## What next

- The [Language](/Udav/en/language/) section covers everything used here in detail, and classes too.
- [Tests](/Udav/en/tools/testing/) explains how to read failed checks.
- Try on your own: count the total of all expenses or find the most expensive category.

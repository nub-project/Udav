---
title: Modules
description: The standard library, your own modules and packages.
---

A **module** is a file with functions, classes and values that can be **imported** into your program.

## Importing

The standard library, many ready-made modules, is installed together with Python.

```udav run
підключи math
із datetime підключи date
підключи statistics як стат

друкуй(math.sqrt(16), math.floor(2.7))
друкуй(date(2026, 8, 24).weekday())
друкуй(стат.mean([10, 11, 12]))
```

```text
4.0 2
0
11
```

- `підключи math` (`import`) imports a module, and its contents are accessed with a dot.
- `із datetime підключи date` (`from ... import`) takes one name, and no dot is needed.
- `як` (`as`) gives another name.
- `weekday()` gives the number of the day of the week, where `0` is Monday.

`random` gives random numbers; the result is different every time (the choice is between "heads" and "tails"):

```udav
підключи random

друкуй(random.randint(1, 100))
друкуй(random.choice(["орел", "решка"]))
```

## Your own modules

Any `.udav` file is a module. Put `привітання.udav` ("greeting") next to the program; `ПОДЯКА` means "gratitude" and holds "Thank you!":

```udav title="привітання.udav"
ПОДЯКА = "Дякую!"

функція привітати(прізвисько):
    друкуй(f"Привіт, {прізвисько}!")
```

In the program import it by the file name without the extension:

```udav run
із привітання підключи привітати, ПОДЯКА

привітати("Оля")
друкуй(ПОДЯКА)
```

```text
Привіт, Оля!
Дякую!
```

## Packages

A folder with modules is called a **package**. Say there is a file `крамниця/ціни.udav` ("shop/prices"), with a function that applies a discount:

```udav title="крамниця/ціни.udav"
функція зі_знижкою(ціна, відсоток):
    поверни ціна - ціна * відсоток / 100
```

```udav run
із крамниця.ціни підключи зі_знижкою

друкуй(зі_знижкою(200, 10))
```

```text
180.0
```

Inside a package a neighbouring module can be imported relatively, with a dot: `із . підключи ціни`.

## Code only for a direct run

On import a module is executed whole. To have part of the code run only when the file is started directly, check `__name__`. `калькулятор` means "calculator" and `додати` "add":

```udav run title="калькулятор.udav"
функція додати(а, б):
    поверни а + б

якщо __name__ == "__main__":
    друкуй(додати(2, 3))
```

```text
5
```

```udav run
із калькулятор підключи додати

друкуй(додати(10, 20))
```

```text
30
```

## Packages from PyPI and Python

Packages installed with `pip install` into the same Python are imported the same way. Udav can be mixed with Python:

- `.udav` imports `.py` modules;
- Python code imports `.udav` modules after `import udav`;
- if `m.py` and `m.udav` lie side by side, `m.py` wins.

Do not name your modules like modules of the standard library (`random.udav`, `math.udav`) or like [built-in names](/Udav/en/reference/keywords/) (`список.udav`).

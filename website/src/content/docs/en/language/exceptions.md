---
title: Exceptions
description: How to catch and raise errors and work with files safely.
---

An **exception** is a message that a command cannot be carried out. If it is not caught, the program stops. The example prints "Starting", divides by zero and never reaches "We will not get here":

```udav run error
друкуй("Починаємо")
друкуй(10 / 0)
друкуй("Сюди не дійдемо")
```

```text
Починаємо
Трасування (найновіший виклик останній):
  Файл "/проєкт/програма.udav", рядок 2, у <module>
    друкуй(10 / 0)
           ~~~^~~
ZeroDivisionError: ділення на нуль
```

The output starts with "Traceback (most recent call last)". The last line names the kind of exception and explains what happened: "division by zero". More on the [Errors](/Udav/en/tools/errors/) page.

## `спробуй` and `перехопи`

Code that may fail is written in a `спробуй` (`try`) block. When an exception occurs in it, the matching `перехопи` (`except`) block runs and the program goes on. The function `поділити` ("divide") is called with good values, with zero, and with the word "ten":

```udav run
функція поділити(а, б):
    спробуй:
        результат = ціле(а) / ціле(б)
    перехопи ZeroDivisionError:
        друкуй("На нуль ділити не можна")
    перехопи ValueError як помилка:
        друкуй("Це не число:", помилка)
    інакше:
        друкуй("Результат:", результат)
    наприкінці:
        друкуй("---")

поділити("10", "4")
поділити("10", "0")
поділити("десять", "2")
```

```text
Результат: 2.5
---
На нуль ділити не можна
---
Це не число: invalid literal for int() with base 10: 'десять'
---
```

The messages are "Cannot divide by zero", "This is not a number" and "Result".

- `як помилка` (`as error`) gives access to the exception itself; its text stays English.
- `інакше` (`else`) runs if there was no exception.
- `наприкінці` (`finally`) always runs.

Catch only the kinds you know how to handle. A bare `перехопи:` also hides errors you need to know about.

| Exception | When it occurs |
| --- | --- |
| `NameError` | the name does not exist |
| `TypeError` | a value of the wrong type |
| `ValueError` | the type is right but the value is not |
| `ZeroDivisionError` | division by zero |
| `IndexError` | no item with this number |
| `KeyError` | no such key in a dictionary |
| `AttributeError` | the value has no such attribute |
| `FileNotFoundError` | the file does not exist |
| `ModuleNotFoundError` | the module does not exist |

## Asking until it works

The program asks "How old are you?" until it gets digits, then says how old you will be in a year. The user first types `п'ять` ("five"):

<!-- stdin
п'ять
5
-->

```udav run
поки правда:
    спробуй:
        вік = ціле(запитай("Скільки вам років? "))
        перерви
    перехопи ValueError:
        друкуй("Введіть число цифрами")

друкуй("Через рік буде", вік + 1)
```

```text
Скільки вам років? п'ять
Введіть число цифрами
Скільки вам років? 5
Через рік буде 6
```

## `кинь` and your own exceptions

`кинь` (`raise`) creates an exception. A kind of your own is a class that inherits from `Exception`. Here `НедостатньоГрошей` means "not enough money", and `зняти` "withdraw"; the messages are "the amount must be positive", "short by ... hryvnias" and "Declined":

```udav run
клас НедостатньоГрошей(Exception):
    пропусти

функція зняти(баланс, сума):
    якщо сума <= 0:
        кинь ValueError("сума має бути додатною")
    якщо сума > баланс:
        кинь НедостатньоГрошей(f"бракує {сума - баланс} грн")
    поверни баланс - сума

спробуй:
    зняти(100, 150)
перехопи НедостатньоГрошей як помилка:
    друкуй("Відмова:", помилка)
```

```text
Відмова: бракує 50 грн
```

## `переконайся`

`переконайся` (`assert`) checks something that is always true in a correct program. If the condition is false, an `AssertionError` with your explanation occurs. To check user input use `якщо` and `кинь`: running Python with the `-O` flag turns off every `переконайся`. The message below is "age cannot be negative".

```udav run
вік = -3
спробуй:
    переконайся вік >= 0, "вік не може бути від'ємним"
перехопи AssertionError як помилка:
    друкуй(помилка)
```

```text
вік не може бути від'ємним
```

## Files and `маючи`

`маючи` (`with`) guarantees that a resource, such as a file, is closed even when an exception occurred inside. The program writes two lines to a notes file, reads them back, and reports "There is no such file" for a missing one:

```udav run
маючи open("нотатки.txt", "w", encoding="utf-8") як файл:
    файл.write("перший рядок\n")
    файл.write("другий рядок\n")

маючи open("нотатки.txt", encoding="utf-8") як файл:
    для рядочок серед файл:
        друкуй(рядочок.strip())

спробуй:
    open("немає.txt", encoding="utf-8")
перехопи FileNotFoundError:
    друкуй("Такого файлу немає")
```

```text
перший рядок
другий рядок
Такого файлу немає
```

`"w"` opens a file for writing and erases the old contents, `"a"` appends to the end, and without a mark the file is only read.

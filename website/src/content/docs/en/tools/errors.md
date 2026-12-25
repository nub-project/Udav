---
title: Errors
description: How to read Udav error messages.
---

Udav reports errors in Ukrainian, on the lines you wrote in the `.udav` file. They go to stderr, and the program exits with code `1`.

In the examples every program is saved as `/проєкт/програма.udav`. You will see the full path of your own file instead.

## Reading a message

```udav
функція середнє(оцінки):
    поверни sum(оцінки) / довжина(оцінки)

друкуй(середнє([10, 12]))
друкуй(середнє([]))
```

The program first prints `11.0` and stops at the second call:

```text
Трасування (найновіший виклик останній):
  Файл "/проєкт/програма.udav", рядок 5, у <module>
    друкуй(середнє([]))
           ~~~~~~~^^^^
  Файл "/проєкт/програма.udav", рядок 2, у середнє
    поверни sum(оцінки) / довжина(оцінки)
            ~~~~~~~~~~~~^~~~~~~~~~~~~~~~~
ZeroDivisionError: ділення на нуль
```

- The **traceback** (`Трасування`, most recent call last) shows the way to the error: first line 5 (`рядок 5`), where `середнє` is called, then line 2, where it failed.
- Under each line of code, `~` and `^` mark the failing spot, with `^` on the operation itself.
- The **last line** says what happened, here "division by zero". Start reading there.

`<module>` means code outside any function.

## Syntax errors

Udav finds these before running, so no line of that file is executed. `python tools/udav.py --check програма.udav` prints the same message.

### Missing colon

"Missing ':'".

```udav
вік = 20
якщо вік >= 18
    друкуй("дорослий")
```

```text
  Файл "/проєкт/програма.udav", рядок 2
    якщо вік >= 18
                  ^
SyntaxError: пропущено ':'
```

### Unclosed bracket

"Bracket '(' was never closed".

```udav
друкуй("Привіт"
```

```text
  Файл "/проєкт/програма.udav", рядок 1
    друкуй("Привіт"
          ^
SyntaxError: дужку '(' не закрито
```

### Unclosed quote

"The string is not closed with a quote".

```udav
друкуй("Привіт)
```

```text
  Файл "/проєкт/програма.udav", рядок 1
    друкуй("Привіт)
           ^
SyntaxError: рядок не закрито лапкою
```

### Indentation

"Expected an indented block after 'якщо' (line 1)".

```udav
якщо правда:
друкуй("так")
```

```text
  Файл "/проєкт/програма.udav", рядок 2
    друкуй("так")
    ^
IndentationError: після 'якщо' (рядок 1) очікується блок з відступом
```

## Runtime errors

### Unknown name

"Name 'прізвіще' is not defined. Did you mean 'прізвище'?" Udav suggests a similar name when there is one.

```udav
прізвище = "Коваль"
друкуй(прізвіще)
```

```text
Трасування (найновіший виклик останній):
  Файл "/проєкт/програма.udav", рядок 2, у <module>
    друкуй(прізвіще)
           ^^^^^^^^
NameError: назву 'прізвіще' не визначено. Можливо, ви мали на увазі 'прізвище'?
```

### Wrong type

"Cannot add a string and an integer".

```udav
вік = 20
друкуй("Вік: " + вік)
```

```text
Трасування (найновіший виклик останній):
  Файл "/проєкт/програма.udav", рядок 2, у <module>
    друкуй("Вік: " + вік)
           ~~~~~~~~^~~~~
TypeError: не можна додати рядок і ціле
```

### Other common errors

| Code | Last line of the message |
| --- | --- |
| `друкуй(ціле("п'ять"))` | `ValueError: ціле(): "п'ять" не є цілим числом` |
| `друкуй(10 / 0)` | `ZeroDivisionError: ділення на нуль` |
| `друкуй([1, 2, 3][3])` | `IndexError: індекс поза межами списку` |
| `друкуй({"Оля": 12}["Ігор"])` | `KeyError: немає ключа 'Ігор'` |
| `друкуй("текст".додай)` | `AttributeError: об'єкт типу рядок не має атрибута 'додай'` |
| `підключи немає_такого` | `ModuleNotFoundError: немає модуля 'немає_такого'` |
| `open("нема.txt")` | `FileNotFoundError: файл або теку не знайдено: 'нема.txt'` |

## What stays English

Exception names (`NameError`, `ValueError` and so on) are the same as in Python: you catch them and search for them by these names.

Only common errors are explained. Other messages are shown as Python gives them:

```udav
друкуй(1 < "а")
```

```text
Трасування (найновіший виклик останній):
  Файл "/проєкт/програма.udav", рядок 1, у <module>
    друкуй(1 < "а")
           ^^^^^^^
TypeError: '<' not supported between instances of 'int' and 'str'
```

These stay English too:

- the text of an exception caught with `перехопи`: `друкуй(помилка)` prints, for example, `division by zero`;
- tracebacks of errors in other threads (`threading`).

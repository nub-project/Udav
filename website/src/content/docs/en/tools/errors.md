---
title: Errors
description: How to read Udav error messages.
---

Udav shows errors in Ukrainian on the lines you wrote in the `.udav` file. They go to stderr, and the program ends with code `1`.

In the examples every program is saved in the file `/проєкт/програма.udav`. You will see the full path of your file instead.

## How to read a message

Say there is a module `звіт.udav` ("report") that averages an empty list of grades:

```udav title="звіт.udav"
оцінки = []
середнє = sum(оцінки) / довжина(оцінки)
```

The program prints "Counting" and imports it:

```udav run error
друкуй("Рахуємо")
підключи звіт
```

```text
Рахуємо
Трасування (найновіший виклик останній):
  Файл "/проєкт/програма.udav", рядок 2, у <module>
    підключи звіт
  Файл "/проєкт/звіт.udav", рядок 2, у <module>
    середнє = sum(оцінки) / довжина(оцінки)
              ~~~~~~~~~~~~^~~~~~~~~~~~~~~~~
ZeroDivisionError: ділення на нуль
```

- The **traceback** (`Трасування`, "most recent call last") shows the way to the error: first line 2 of the program, where the module is imported, then line 2 of the module, where everything broke. `Файл` is "File" and `рядок` is "line". Function calls are shown the same way, each separately.
- The `~` and `^` marks under a line of code point at the place of the error, and `^` at the operation itself. They may differ slightly between Python versions.
- **The last line** explains what happened, here "division by zero". Start reading from it.

`<module>` means code outside functions.

## Syntax errors

Udav finds such errors before running, so no line of that file is executed. [`udav --check`](/Udav/en/tools/running/#checking-without-running) prints the same message.

### Missing colon

The message is "':' is missing".

```udav run error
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

"The bracket '(' is not closed".

```udav run error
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

```udav run error
друкуй("Привіт)
```

```text
  Файл "/проєкт/програма.udav", рядок 1
    друкуй("Привіт)
           ^
SyntaxError: рядок не закрито лапкою
```

### Indentation

"An indented block is expected after 'якщо' (line 1)".

```udav run error
якщо правда:
друкуй("так")
```

```text
  Файл "/проєкт/програма.udav", рядок 2
    друкуй("так")
    ^
IndentationError: після 'якщо' (рядок 1) очікується блок з відступом
```

## Errors during execution

### Unknown name

If there is a similar name, Udav suggests it. The message is "the name ... is not defined. Did you mean ...?"

```udav run error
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

"Cannot add a string and an int".

```udav run error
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

| Code | Last line of the message | Meaning |
| --- | --- | --- |
| `друкуй(ціле("п'ять"))` | `ValueError: ціле(): "п'ять" не є цілим числом` | the text is not an integer |
| `друкуй(10 / 0)` | `ZeroDivisionError: ділення на нуль` | division by zero |
| `друкуй([1, 2, 3][3])` | `IndexError: індекс поза межами списку` | list index out of range |
| `друкуй({"Оля": 12}["Ігор"])` | `KeyError: немає ключа 'Ігор'` | no such key |
| `друкуй("текст".додай)` | `AttributeError: об'єкт типу рядок не має атрибута 'додай'` | the string has no such attribute |
| `підключи немає_такого` | `ModuleNotFoundError: немає модуля 'немає_такого'` | no such module |
| `open("нема.txt")` | `FileNotFoundError: файл або теку не знайдено: 'нема.txt'` | no such file or folder |

## What stays English

The names of exceptions (`NameError`, `ValueError` and others) are the same as in Python: you catch them and look up explanations by them.

Only common errors are explained. Other messages are shown as Python gives them:

```udav run error
друкуй(1 < "а")
```

```text
Трасування (найновіший виклик останній):
  Файл "/проєкт/програма.udav", рядок 1, у <module>
    друкуй(1 < "а")
           ^^^^^^^
TypeError: '<' not supported between instances of 'int' and 'str'
```

These also stay English:

- the text of an exception caught with `перехопи`: `друкуй(помилка)` prints, for example, `division by zero`;
- tracebacks of errors in other threads (`threading`).

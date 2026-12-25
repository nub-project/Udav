---
title: Tests
description: How to write tests and run them with udav test.
---

A test checks that a program does what you expect of it. Tests go in files whose names end in `.test.udav`, next to the code they test. `python tools/udav.py test` runs them.

## A first test

Create a folder `крамниця` ("shop") with two files in the repository root.

`крамниця/кошик.udav` (the cart: `сума` is the total, `зі_знижкою` is the discounted price):

```udav
функція сума(ціни):
    поверни sum(ціни)

функція зі_знижкою(ціна, відсоток):
    поверни ціна - відсоток
```

`крамниця/кошик.test.udav`:

```udav
із кошик підключи сума, зі_знижкою

тест "додає ціни":
    переконайся сума([10, 20]) == 30

тест "порожній кошик нічого не коштує":
    переконайся сума([]) == 0

тест "рахує знижку":
    переконайся зі_знижкою(200, 10) == 180
```

```bash
python tools/udav.py test крамниця
```

```text
PASS додає ціни
PASS порожній кошик нічого не коштує
FAIL рахує знижку: рядок 10: значення не рівні: ліворуч 190, праворуч 180
2 пройдено, 1 провалено
```

The third test found a bug: `зі_знижкою` subtracts the percentage as if it were money. The report says "line 10 of the test file: values are not equal: left 190, right 180", where left and right are the two sides of `==`. The last line reads "2 passed, 1 failed". Change the function to `поверни ціна - ціна * відсоток // 100` and all three tests pass.

## Running

```bash
python tools/udav.py test                          # everything in the current folder and below
python tools/udav.py test крамниця                 # this folder only
python tools/udav.py test крамниця/кошик.test.udav # this file only
python tools/udav.py test крамниця --filter кошик  # tests with "кошик" in the name
```

You can name several folders and files. `--filter` looks for a part of the test name and is case-sensitive.

| Exit code | When |
| --- | --- |
| `0` | Nothing failed, including when no tests were found |
| `1` | A test failed, or a test file could not be read or compiled |
| `2` | A wrong invocation: unknown option, missing path, a file that is not `*.test.udav` |

Finding no tests is not an error, so check the number of passed tests: a typo after `--filter` goes unnoticed otherwise.

## Assertions

A test passes when its block finishes without an error. Check things with `переконайся` (`assert`): a condition and, optionally, a message after a comma.

`перевірки.test.udav`:

```udav
тест "з повідомленням":
    переконайся 2 * 2 == 5, "таблиця множення"

тест "інша умова":
    переконайся 3 > 5

тест "помилка в коді":
    друкуй(1 / 0)
```

```text
FAIL з повідомленням: рядок 2: таблиця множення (ліворуч 4, праворуч 5)
FAIL інша умова: рядок 5: твердження хибне
FAIL помилка в коді: рядок 8: ZeroDivisionError: ділення на нуль
0 пройдено, 3 провалено
```

The second line says "the assertion is false", the third "division by zero". Both values are shown only for `переконайся a == b` written in the test file itself, not in imported modules and not for other conditions.

### Expecting an exception

To check that code raises an exception, catch it and fail the test in the `інакше` (`else`) branch:

`помилки.test.udav`:

```udav
тест "текст не є числом":
    спробуй:
        ціле("п'ять")
    перехопи ValueError:
        пропусти
    інакше:
        переконайся неправда, "очікували ValueError"

тест "а це число":
    спробуй:
        ціле("5")
    перехопи ValueError:
        пропусти
    інакше:
        переконайся неправда, "очікували ValueError"
```

```text
PASS текст не є числом
FAIL а це число: рядок 15: очікували ValueError
1 пройдено, 1 провалено
```

## Rules

- `тест "назва":` blocks go only at the top level of a `*.test.udav` file, each with its own name within the file.
- Every test runs in a process of its own. The code outside the tests runs again for each of them, so one test does not see what another changed in variables. Changes to files on disk remain.
- An error in one test does not stop the others. A file that does not compile counts as one failure, and the other files still run.
- Test files cannot be imported or run as programs. Keep shared code in ordinary `.udav` modules.
- `тест` is not a reserved word: elsewhere it is an ordinary name.

---
title: Strings
description: Text, f-strings, parts of a string and actions on it.
---

A **string** is text in quotes. Double `"..."` and single `'...'` quotes mean the same, so one kind is handy when the text contains the other. The example prints the word 'udav' in quotes, a book title, two lines, and a text spanning several lines:

```udav run
друкуй("Слово 'удав' у лапках")
друкуй('Книга "Кобзар"')
друкуй("Перший рядок\nДругий рядок")
друкуй("""Текст у потрійних лапках
може займати кілька рядків.""")
```

```text
Слово 'удав' у лапках
Книга "Кобзар"
Перший рядок
Другий рядок
Текст у потрійних лапках
може займати кілька рядків.
```

A backslash introduces a special character: `\n` is a new line, `\t` a tab, `\"` a quote, `\\` the backslash itself.

## Joining and repeating

```udav run
прізвисько = "Оля"
друкуй("Привіт, " + прізвисько + "!")
друкуй("-" * 10)
друкуй(довжина(прізвисько))
```

```text
Привіт, Оля!
----------
3
```

A number cannot be added to a string: convert it with `рядок` (`str`) first or use an f-string.

## F-strings

A string with the letter `f` before the quotes evaluates everything inside `{}`. Here `Оля` (Olia) pays ("платить") twice the price ("ціна"):

```udav run
прізвисько = "Оля"
ціна = 49.5
друкуй(f"{прізвисько} платить {ціна * 2} грн")
друкуй(f"Ціна: {ціна:.2f}")
друкуй(f"[{прізвисько:>6}]")
```

```text
Оля платить 99.0 грн
Ціна: 49.50
[   Оля]
```

The look is set after a colon: `.2f` means two digits after the point, `>6` means align to the right within six characters.

## Characters and slices

Every character has a number, its **index**. Counting starts at `0`, and negative indexes count from the end. A **slice** `[start:end]` takes a part; the character with the number `end` is not included. `слово` means "word", and `програма` "program".

```udav run
слово = "програма"
друкуй(слово[0], слово[1], слово[-1])
друкуй(слово[0:3])
друкуй(слово[3:])
друкуй(слово[::-1])
```

```text
п р а
про
грама
амаргорп
```

A string cannot be changed: actions on it create a new one.

## Actions on a string

Actions that belong to the value itself are called **methods**. They are called with a dot. The phrase below is "Mum washed the frame", and `вікно` is "window":

```udav run
фраза = "  Мама мила раму  "
чиста = фраза.strip()

друкуй(чиста.upper())
друкуй(чиста.lower())
друкуй(чиста.replace("раму", "вікно"))
друкуй(чиста.split())
друкуй(", ".join(["а", "б", "в"]))
друкуй(чиста.startswith("Мама"), чиста.count("м"), чиста.find("мила"))
```

```text
МАМА МИЛА РАМУ
мама мила раму
Мама мила вікно
['Мама', 'мила', 'раму']
а, б, в
True 3 5
```

| Method | What it does |
| --- | --- |
| `strip()` | removes spaces from the ends |
| `upper()`, `lower()` | upper or lower case |
| `replace(old, new)` | replaces parts |
| `split(separator)` | cuts into a list |
| `join(list)` | joins a list of strings |
| `startswith(text)`, `endswith(text)` | checks the beginning or the end |
| `count(text)`, `find(text)` | counts, finds the number of the first occurrence (or `-1`) |

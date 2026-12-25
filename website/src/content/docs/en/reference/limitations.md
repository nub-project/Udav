---
title: Known limitations
description: Peculiarities of the current version of Udav that are worth knowing.
---

This is the current behaviour. Some of it is rules of the language, some will be fixed.

## English Python names

Only the words from the [table](/Udav/en/reference/keywords/) are translated. Methods, modules and the other built-in functions stay English: `sorted`, `open`, `append`, `random`.

## Reserved words

The keywords from the table cannot be used as names, including attributes and keyword arguments.

## `обери` and `випадок` on one line

These words are keywords only when the logical line ends in `:`. So write the body of a branch on a new line: `випадок 2: пропусти` gives a syntax error ("invalid syntax").

```udav run error
обери 2:
    випадок 2: пропусти
```

```text
  Файл "/проєкт/програма.udav", рядок 2
    випадок 2: пропусти
    ^^^^^^^
SyntaxError: неправильний синтаксис
```

## F-strings with `=`

In `f"{не x=}"` Python repeats the already translated expression in the text: `not x=False`.

## Submodules named like built-ins

Every `.udav` module has the attributes `список`, `рядок` and the other [built-in names](/Udav/en/reference/keywords/). So `із пакет підключи список` gives the built-in `list`, not the file `пакет/список.udav`, if nothing has imported it yet. Better not name modules that way.

## `multiprocessing` on Linux with Python 3.14

The default way of starting processes there, `forkserver`, gives a `SyntaxError` in `.udav` programs. Choose `spawn` at the start of the program:

```udav
підключи multiprocessing

якщо __name__ == "__main__":
    multiprocessing.set_start_method("spawn")
```

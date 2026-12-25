---
title: Known limitations
description: Quirks of the current Udav version worth knowing about.
---

This is current behaviour, not rules of the language. Some of it will be fixed.

## Error messages

- Python's messages are in English.
- Tracebacks also show Udav's internal frames.
- The `^` markers may sit under the wrong characters, because a Ukrainian word and its translation differ in length.

## No `udav` command

Udav runs as `python -m udav` from the root of the [repository](../../start/install/).

## English Python names

Only the words in the [table](../keywords/) are translated. Methods, modules and the other built-in functions stay English: `sorted`, `open`, `append`, `random`.

## Reserved words

The keywords in the table cannot be used as names, including attributes and keyword arguments.

## F-strings with `=`

In `f"{не x=}"` Python echoes the translated expression: `not x=False`.

## Submodules named like built-ins

Every `.udav` module has the attributes `список`, `рядок` and the other [built-in names](../keywords/). So `із пакет підключи список` gives the built-in `list`, not the file `пакет/список.udav`, unless something has imported it already. Better not to name modules that way.

## `multiprocessing` on Windows

A `.udav` program that uses `multiprocessing` hangs on Windows.

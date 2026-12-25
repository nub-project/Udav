---
title: Values and types
description: Variables, numbers, booleans, None and type conversion.
---

A **value** is what a program works with: a number, a text and so on. Every value has a **type**, and the type decides what can be done with it.

## Variables

A **variable** is the name of a value. It appears the first time something is assigned to it with `=`; it does not have to be declared separately. `вік` means "age".

```udav run
вік = 20
друкуй(вік)
вік = вік + 1
друкуй(вік)
```

```text
20
21
```

`=` does not mean "equals" but "remember the value on the right under the name on the left".

A name consists of letters, digits and `_`, and does not start with a digit. It has no spaces, so words are joined like this: `ціна_квитка` ("ticket price"). [Keywords](/Udav/en/reference/keywords/) (`та`, `як`, `не`, `для`, `далі`, `із` and others) cannot be names.

## Basic types

The variables below are the number of tickets, the price, the city (Lviv), whether there is a discount, and a present:

```udav run
квитки = 3                # integer
ціна = 49.5               # float, with a point
місто = "Львів"           # string
є_знижка = правда         # boolean
подарунок = нічого        # no value

друкуй(квитки, ціна, місто, є_знижка, подарунок)
друкуй(квитки * ціна)
```

```text
3 49.5 Львів True None
148.5
```

| Type | Examples | Name in Python |
| --- | --- | --- |
| integer | `3`, `-10`, `1_000_000` | `int` |
| float | `49.5`, `-0.25` | `float` |
| string | `"Львів"`, `'а'` | `str` |
| boolean | `правда`, `неправда` | `bool` |
| empty value | `нічого` | `NoneType` |

Note that `друкуй` shows `правда`, `неправда` and `нічого` the way Python calls them: `True`, `False`, `None`.

A type belongs to the value, not to the variable: a value of another type can be assigned to the same variable later. The `type` function tells the type:

```udav run
друкуй(type(3).__name__, type(3.0).__name__, type("3").__name__)
```

```text
int float str
```

## Numbers

Integers can be arbitrarily large. Floats are stored approximately, so a result may differ slightly from what you expect. `round` rounds:

```udav run
друкуй(2 ** 100)
друкуй(0.1 + 0.2)
друкуй(round(0.1 + 0.2, 2))
```

```text
1267650600228229401496703205376
0.30000000000000004
0.3
```

## Type conversion

The text `"5"` and the number `5` are different values. `ціле` (`int`), `дійсне` (`float`) and `рядок` (`str`) convert a value from one type to another. `Мені` in the example means "I am".

```udav run
текст = "5"
друкуй(текст + текст)
друкуй(ціле(текст) + ціле(текст))
друкуй(дійсне("2.5") * 2)
друкуй("Мені " + рядок(20))
друкуй(ціле(9.9))
```

```text
55
10
5.0
Мені 20
9
```

`ціле` does not round a float, it drops the fractional part. If a text does not look like a number, as in `ціле("п'ять")` ("five" in words), an [exception](/Udav/en/language/exceptions/) occurs.

## Input

`запитай` (`input`) always returns a string, so numbers have to be converted. The program asks "How many tickets?" and prints the sum "to pay":

<!-- stdin
4
-->

```udav run
кількість = ціле(запитай("Скільки квитків? "))
друкуй("До сплати:", кількість * 50)
```

Here the user typed `4`:

```text
Скільки квитків? 4
До сплати: 200
```

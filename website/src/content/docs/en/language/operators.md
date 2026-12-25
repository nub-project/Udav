---
title: Operators
description: Arithmetic, comparisons, logic and membership tests.
---

An **operator** is a sign or a word that combines values and gives a new one.

## Arithmetic

```udav run
друкуй(7 + 2, 7 - 2, 7 * 2)
друкуй(7 / 2)     # division, always gives a float
друкуй(7 // 2)    # division rounded down
друкуй(7 % 2)     # remainder of the division
друкуй(7 ** 2)    # raising to a power
```

```text
9 5 14
3.5
3
1
49
```

The order of operations is as in mathematics: first `**`, then `*`, `/`, `//`, `%`, then `+` and `-`. Parentheses change the order. Dividing by zero is not allowed.

```udav run
друкуй(2 + 3 * 4)
друкуй((2 + 3) * 4)
```

```text
14
20
```

## Augmented assignment

`x += 1` means `x = x + 1`. `-=`, `*=`, `/=`, `//=`, `%=`, `**=` work the same way. `рахунок` means "account".

```udav run
рахунок = 100
рахунок += 50
рахунок -= 30
рахунок *= 2
друкуй(рахунок)
```

```text
240
```

## Comparisons

A comparison gives `правда` or `неправда` (printed as `True` and `False`).

| Operator | Meaning |
| --- | --- |
| `==` | equal |
| `!=` | not equal |
| `<`, `>` | less, greater |
| `<=`, `>=` | at most, at least |

```udav run
вік = 15
друкуй(вік == 15, вік != 15, вік >= 18)
друкуй(10 < вік < 20)
```

```text
True False False
True
```

## Logic

`та` (`and`) is true when both parts are true. `або` (`or`) is true when at least one is. `не` (`not`) flips a value. `є_квиток` means "has a ticket".

```udav run
вік = 15
є_квиток = правда

друкуй(вік >= 12 та є_квиток)
друкуй(вік < 7 або вік > 65)
друкуй(не є_квиток)
```

```text
True
False
False
```

`та` and `або` evaluate the second part only when the first is not enough for the answer.

## `серед` and `це`

`серед` (`in`) checks whether something is inside a string, a list or another [collection](/Udav/en/language/collections/). `не серед` means the opposite.

```udav run
друкуй("а" серед "мак")
друкуй(3 серед [1, 2])
друкуй(3 не серед [1, 2])
```

```text
True
False
True
```

`це` (`is`) checks whether two names mean the same object, not just equal values. Most often it is used to compare with `нічого`:

```udav run
а = [1, 2]
б = [1, 2]
друкуй(а == б, а це б)

відповідь = нічого
друкуй(відповідь це нічого, відповідь це не нічого)
```

```text
True False
True False
```

## Choosing a value

`а якщо умова інакше б` (`a if condition else b`) gives `а` when the condition is true and `б` when it is not. Below the ticket is "adult" or "child":

```udav run
вік = 15
квиток = "дорослий" якщо вік >= 18 інакше "дитячий"
друкуй(квиток)
```

```text
дитячий
```

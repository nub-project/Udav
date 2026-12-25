---
title: Collections
description: Lists, tuples, dictionaries and sets.
---

A **collection** is a value that contains other values.

| Collection | Notation | Feature |
| --- | --- | --- |
| list | `[1, 2, 3]` | ordered, can be changed |
| tuple | `(1, 2)` | ordered, cannot be changed |
| dictionary | `{"Оля": 12}` | values by key |
| set | `{1, 2, 3}` | no repeats and no order |

## Lists

The list holds fruit (`фрукти`): apple, pear, then plum, apricot and banana.

```udav run
фрукти = ["яблуко", "груша"]

фрукти.append("слива")        # add to the end
фрукти.insert(0, "абрикос")   # insert at position 0
фрукти[1] = "банан"           # replace
друкуй(фрукти)
друкуй(довжина(фрукти), фрукти[0], фрукти[-1])
друкуй(фрукти[1:3])

останній = фрукти.pop()       # take from the end
фрукти.remove("банан")        # remove by value
друкуй(останній, фрукти)
```

```text
['абрикос', 'банан', 'груша', 'слива']
4 абрикос слива
['банан', 'груша']
слива ['абрикос', 'груша']
```

Numbers (**indexes**) start at `0`. Accessing a number that does not exist causes an `IndexError`. `видали фрукти[0]` (`del`) removes an item by number.

For numbers there are `sum`, `min`, `max`, and `sorted` gives a new sorted list:

```udav run
числа = [5, 1, 4]
друкуй(sum(числа), min(числа), max(числа))
друкуй(sorted(числа), числа)
числа.sort()
друкуй(числа)
```

```text
10 1 5
[1, 4, 5] [5, 1, 4]
[1, 4, 5]
```

### Two names of one list

Assignment does not copy a list: both names mean the same one. `copy()` makes a copy. The names below are "first", "the same one" and "copy".

```udav run
перший = [1, 2]
той_самий = перший
копія = перший.copy()

перший.append(3)
друкуй(той_самий)
друкуй(копія)
```

```text
[1, 2, 3]
[1, 2]
```

## Tuples

A tuple is handy for several values that go together. It can be **unpacked** into variables. `точка` means "point".

```udav run
точка = (3, 4)
х, у = точка
друкуй(х, у, точка[0])

а, б = 1, 2
а, б = б, а
друкуй(а, б)

перший, *решта = [1, 2, 3, 4]
друкуй(перший, решта)
```

```text
3 4 3
2 1
1 [2, 3, 4]
```

## Dictionaries

A **dictionary** stores pairs of a key and a value: a value is found quickly by its key. Keys do not repeat. Here the dictionary holds ages (`вік`) by name.

```udav run
вік = {"Оля": 12, "Ігор": 14}

вік["Ніна"] = 11
вік["Оля"] += 1
друкуй(вік["Оля"])
друкуй(вік.get("Петро"), вік.get("Петро", 0))
друкуй("Ігор" серед вік)
видали вік["Ігор"]

для прізвисько, роки серед вік.items():
    друкуй(прізвисько, роки)
```

```text
13
None 0
True
Оля 13
Ніна 11
```

Accessing a missing key with `вік["Петро"]` causes a `KeyError`, while `get` returns `нічого` or the given value.

## Sets

The set below holds visitors (`відвідувачі`):

```udav run
відвідувачі = {"Оля", "Ігор", "Оля"}
друкуй(довжина(відвідувачі))
відвідувачі.add("Ніна")
друкуй(sorted(відвідувачі))

а = {1, 2, 3}
б = {2, 3, 4}
друкуй(sorted(а & б), sorted(а | б), sorted(а - б))
```

```text
2
['Ігор', 'Ніна', 'Оля']
[2, 3] [1, 2, 3, 4] [1]
```

`&` gives the common items, `|` all of them together, `-` those only in the first. `set()` creates an empty set, because `{}` is an empty dictionary.

## Walking with a number

`enumerate` gives a number together with an item, `zip` goes over two collections at once. `прізвиська` are names and `бали` scores.

```udav run
прізвиська = ["Оля", "Ігор"]
бали = [11, 9]

для номер, прізвисько серед enumerate(прізвиська, 1):
    друкуй(номер, прізвисько)

для прізвисько, бал серед zip(прізвиська, бали):
    друкуй(прізвисько, бал)
```

```text
1 Оля
2 Ігор
Оля 11
Ігор 9
```

## Comprehensions

A new collection can be built with one expression: "what to take", `для` (`for`), "from where", and optionally `якщо` (`if`). The names are "squares", "even ones" and "lengths" of the words "house" and "school".

```udav run
квадрати = [х * х для х серед діапазон(6)]
парні = [х для х серед квадрати якщо х % 2 == 0]
довжини = {слово: довжина(слово) для слово серед ["дім", "школа"]}

друкуй(квадрати)
друкуй(парні)
друкуй(довжини)
```

```text
[0, 1, 4, 9, 16, 25]
[0, 4, 16]
{'дім': 3, 'школа': 5}
```

---
title: Classes
description: Your own types, objects, methods and inheritance.
---

A **class** describes your own type of values: what data they keep and what they can do. A value of a class is called an **object**.

## Class and object

The class `Собака` ("dog") has a nickname and an age, and can bark (`гавкнути`); "Гав" is "Woof".

```udav run
клас Собака:
    функція __init__(своє, прізвисько, вік):
        своє.прізвисько = прізвисько
        своє.вік = вік

    функція гавкнути(своє):
        поверни f"{своє.прізвисько}: Гав!"


пес = Собака("Лорд", 3)
цуцик = Собака("Бім", 1)

друкуй(пес.гавкнути())
друкуй(цуцик.гавкнути())

пес.вік += 1
друкуй(пес.вік, цуцик.вік)
```

```text
Лорд: Гав!
Бім: Гав!
4 1
```

- `Собака("Лорд", 3)` creates a new object.
- `__init__` (with two underscores on each side) runs during creation and fills in the object.
- `своє` (`self`) is the object itself. It is written as the first parameter of every **method**, that is, a function of a class, and is not passed in a call.
- `своє.вік` is an **attribute**: a variable that belongs to the object.

You can write anything instead of `своє`, but this is the convention: it is the Ukrainian counterpart of `self` in Python.

## How an object is printed

The `__str__` method defines the text with which `друкуй` shows an object. The book has a title and an author.

```udav run
клас Книга:
    функція __init__(своє, назва, автор):
        своє.назва = назва
        своє.автор = автор

    функція __str__(своє):
        поверни f"«{своє.назва}», {своє.автор}"


друкуй(Книга("Кобзар", "Тарас Шевченко"))
```

```text
«Кобзар», Тарас Шевченко
```

Python calls methods with double underscores itself: `__len__` for `довжина`, `__eq__` for `==`.

## Inheritance

A class can take everything from another class and change something. The **parent** class is given in parentheses. `super()` gives access to its methods. The classes are an animal (`Тварина`), a cat (`Кіт`) and a kitten (`Кошеня`); "Няв" is "Meow" and "каже" is "says".

```udav run
клас Тварина:
    функція __init__(своє, прізвисько):
        своє.прізвисько = прізвисько

    функція голос(своє):
        кинь NotImplementedError("Метод реалізується в підкласах")

    функція представитися(своє):
        друкуй(f"{своє.прізвисько} каже: {своє.голос()}")


клас Кіт(Тварина):
    функція голос(своє):
        поверни "Няв!"


клас Кошеня(Кіт):
    функція __init__(своє, прізвисько, мама):
        super().__init__(прізвисько)
        своє.мама = мама

    функція голос(своє):
        поверни super().голос() + " Мррр"


для тварина серед [Кіт("Мурка"), Кошеня("Пух", "Мурка")]:
    тварина.представитися()

друкуй(isinstance(Кошеня("Пух", "Мурка"), Тварина))
```

```text
Мурка каже: Няв!
Пух каже: Няв! Мррр
True
```

`isinstance` checks whether an object is a value of a class or of its descendant. `кинь` (`raise`) is explained on the [Exceptions](/Udav/en/language/exceptions/) page.

## Data classes

When a class only keeps data, `dataclass` writes `__init__`, printing and comparison for you. A line with `@` before a class or a function is called a **decorator**: it adds to what stands below. `Точка` means "point".

```udav run
із dataclasses підключи dataclass

@dataclass
клас Точка:
    х: ціле
    у: ціле = 0

друкуй(Точка(1, 2))
друкуй(Точка(3) == Точка(3, 0))
```

```text
Точка(х=1, у=2)
True
```

`х: ціле` is a **type annotation**: a hint for the reader, Python does not check it.

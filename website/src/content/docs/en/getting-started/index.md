---
title: Getting started
description: What Udav is and where to begin if you have never programmed.
---

Udav is the Python programming language with Ukrainian keywords. A **program** is a text with commands that the computer carries out one by one, from top to bottom. Udav programs are kept in files with the `.udav` extension.

The program below goes through a shopping list (bread, milk, apples) and prints "Buy:" before each item:

```udav run
покупки = ["хліб", "молоко", "яблука"]

для покупка серед покупки:
    друкуй("Купити:", покупка)
```

```text
Купити: хліб
Купити: молоко
Купити: яблука
```

You do not need to know Python or any other language: this guide explains everything from the very beginning. And once you can write Udav, you know Python too: replacing the words is enough to get it, and Udav [can do that itself](../tools/convert/).

Where to begin:

1. [Install Udav](installation/).
2. Write your [first program](first-program/).
3. Work through the [tutorial](tutorial/): it builds a small useful program from scratch.
4. Then read the [Language](../language/) section, page by page or as needed.

If you already know Python, the [word table](../reference/keywords/) and the [How Udav works](../language/) page are enough.

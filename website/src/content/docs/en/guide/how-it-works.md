---
title: How it works
description: Udav replaces Ukrainian keywords with Python and runs the result.
---

Udav has no runtime of its own. It is a word translator: it reads a file line by line and replaces Ukrainian keywords with their Python counterparts. Everything else stays as is.

```udav
якщо а > 0:
    друк("додатнє")
інакше:
    друк("не додатнє")
```

becomes

```python
if а > 0:
    print("додатнє")
else:
    print("не додатнє")
```

## Replacement rules

- A line is split into words by spaces, tabs and punctuation. A word found in the [table](../../reference/keywords/) is replaced.
- The contents of ordinary quoted strings are not touched: `"Це не так"` stays as is.
- Anything not in the table goes to Python unchanged: `len`, `sorted`, `open`, `append`, module names, your variables.
- Indentation, colons, brackets and the other rules of Python apply as usual.

## What follows from this

- All standard library modules and Python packages are available, but their names are English: `отримати random`, `random.randint(1, 100)`.
- Errors come from Python itself, so messages show the translation (`print`, `for`) and not the Ukrainian code. Line numbers match, because lines are never added or removed.
- The words in the table are reserved: you cannot use them as variable names.

## Running

Without `-b` the compiler passes the translation to `python -c`. With `-b` it saves it to a `.py` file. More on the [usage](../../start/usage/) page.

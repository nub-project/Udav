---
title: Usage
description: How to run .udav files and turn them into Python files.
---

Udav files have the `.udav` extension.

## Run

```bash
udav example.udav
```

The compiler translates the file to Python and runs the result right away.

## Save as Python

The `-b` (`--build`) flag does not run the code but saves the translation to a file. `-o` (`--output`) sets the file name, and `.py` is added for you. Without `-o` the file is called `program.py`.

```bash
udav example.udav -o my_file -b
python my_file.py
```

Flags go after the file name. `-o` only makes sense together with `-b`.

## All options

| Option | What it does |
| --- | --- |
| `-h`, `--help` | Shows help |
| `-b`, `--build` | Saves a Python file instead of running |
| `-o`, `--output name` | Name of the Python file (without `.py`) |
| `-i`, `--init` | Copies `udav` to the system folder |
| `-u`, `--uninit` | Removes it from there |

:::caution
On Windows, running without `-b` currently does not work for programs with several lines. Save the code with `-b` and run `python file.py`. Details on the [limitations](../../reference/limitations/) page.
:::

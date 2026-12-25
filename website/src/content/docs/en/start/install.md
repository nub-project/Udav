---
title: Installation
description: How to get Udav and run the first program.
---

Udav is written in Python, so there is nothing to build.

## Requirements

- Python 3.12 or newer in `PATH` (the `python` command on Windows, `python3` on Linux and macOS)

## Install from the repository

```bash
git clone https://github.com/nub-project/Udav.git
cd Udav
python tools/udav.py test/run/greeting_function.udav
```

The `python tools/udav.py` command works from the repository root.

To get the `udav` command everywhere, install the clone with pip (preferably in a venv):

```bash
pip install .
udav --version
```

Next: [how to use Udav](../usage/).

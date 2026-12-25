---
title: Installation
description: How to install Udav from a release on Linux, macOS and Windows.
---

Udav is written in Python, so there is nothing to build: download a file from the [releases page](https://github.com/nub-project/Udav/releases). The files described here are in releases from version 4.0.0 on. In their names `X.Y.Z` stands for the version number.

## Requirements

Udav runs on top of Python, so you need Python first. **`PATH`** is the list of folders in which the terminal looks for commands.

Python 3.12 or newer in `PATH`. Check the version with `python --version` on Windows or `python3 --version` on Linux and macOS.

Extra Python libraries are installed with the `pip` program, and a **venv** is a separate environment with its own set of libraries; a beginner needs neither. Udav runs with the Python found in `PATH`, so in an activated venv programs see the libraries installed into it with pip.

## Linux

The package for Debian, Ubuntu and derivatives:

```bash
sudo apt-get install ./udav-vX.Y.Z-linux.deb
```

The package for Fedora and derivatives:

```bash
sudo dnf install ./udav-vX.Y.Z-linux.rpm
```

The packages require a system `python3` of version 3.12 or newer. They will not install on older systems.

On other distributions take the archive:

```bash
tar -xzf udav-vX.Y.Z-linux.tar.gz
sudo install -m 755 udav-vX.Y.Z-linux/udav.pyz /usr/local/bin/udav
```

## macOS

The system `python3` may be older than 3.12. In that case install a newer Python first, for example from [python.org](https://www.python.org/downloads/). Then:

```bash
tar -xzf udav-vX.Y.Z-macos.tar.gz
sudo mkdir -p /usr/local/bin
sudo install -m 755 udav-vX.Y.Z-macos/udav.pyz /usr/local/bin/udav
```

## Windows

1. Unpack `udav-vX.Y.Z-windows.zip` into a permanent folder.
2. Add the folder with `udav.cmd` and `udav.pyz` to the `PATH` variable.
3. Open a new terminal.

`udav.cmd` calls the `python` command, so it has to be in `PATH`. The `py` launcher alone is not enough.

## Only `udav.pyz`

A release also has the single file `udav.pyz`. It works on each of these systems without installation (`програма.udav` stands for your program file):

```bash
python udav.pyz програма.udav
```

On Linux and macOS write `python3`.

## Checking

Save this line to a file `check.udav` (the text means "Done"):

```udav run title="check.udav"
друкуй("Готово")
```

Run:

```bash
udav --version
udav check.udav
```

The first command shows the Udav version, the second prints:

```text
Готово
```

## From the repository

```bash
git clone https://github.com/nub-project/Udav.git
cd Udav
python tools/udav.py test/run/greeting_function.udav
```

The `python tools/udav.py` command works from the repository root.

To get the `udav` command, install the clone with pip (preferably in a venv):

```bash
pip install .
```

Next: [the first program](/Udav/en/getting-started/first-program/). If you did not install the `udav` command and only cloned the repository, write `python tools/udav.py` wherever the documentation says `udav`.

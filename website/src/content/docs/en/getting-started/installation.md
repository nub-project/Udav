---
title: Installation
description: How to install Udav from a release on Linux, macOS and Windows.
---

Udav is written in Python, so there is nothing to build: download a file from the [releases page](https://github.com/nub-project/Udav/releases). The files described here are part of releases from version 4.0.0 on. `X.Y.Z` in their names stands for the version number.

## Requirements

Python 3.12 or newer in `PATH`. Check the version with `python --version` on Windows or `python3 --version` on Linux and macOS.

Udav runs on the Python found in `PATH`, so in an activated venv your programs see the libraries installed there with pip.

## Linux

The package for Debian, Ubuntu and their derivatives:

```bash
sudo apt-get install ./udav-vX.Y.Z-linux.deb
```

The package for Fedora and its derivatives:

```bash
sudo dnf install ./udav-vX.Y.Z-linux.rpm
```

The packages require the system `python3` to be 3.12 or newer. They do not install on older systems.

On other distributions, use the archive:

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

1. Unpack `udav-vX.Y.Z-windows.zip` into a folder you will keep.
2. Add the folder that holds `udav.cmd` and `udav.pyz` to the `PATH` variable.
3. Open a new terminal.

`udav.cmd` calls the `python` command, so it has to be in `PATH`. The `py` launcher alone is not enough.

## Just `udav.pyz`

A release also has `udav.pyz` as a separate file. It works on each of these systems without installation:

```bash
python udav.pyz program.udav
```

On Linux and macOS write `python3`.

## Check that it works

Save this line to a file named `check.udav`:

```python
друкуй("Готово")
```

Run:

```bash
udav --version
udav check.udav
```

The first command shows the Udav version, the second prints `Готово`.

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

Next: [how to use Udav](../command-line/). If you have installed the `udav` command, write `udav` wherever the documentation shows `python tools/udav.py`.

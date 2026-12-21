---
title: Installation
description: How to build the Udav compiler and make it available from any folder.
---

Udav consists of a C++17 compiler that translates `.udav` into Python, and Python itself, which runs the result.

## Requirements

- Python 3 in `PATH` (the `python` command on Windows, `python3` on Linux and macOS)
- CMake 3.15 or newer
- a C++17 compiler

Ready-made builds for Windows, Linux and macOS are on the [Releases](https://github.com/nub-project/Udav/releases) page. Then there is nothing to build, go to [initialization](#initialization).

## Build

```bash
git clone https://github.com/nub-project/Udav.git
cd Udav
mkdir build
cd build
cmake ..
cmake --build . --config Release
```

The `udav` executable appears in the `build` folder (with Visual Studio: `build/Release`).

## Initialization

Initialization makes `udav` available from any folder.

```bash
./udav --init
```

| System | What happens |
| --- | --- |
| Windows | The file is copied to `C:\Program Files\Udav\udav.exe`. It needs administrator rights, and you add `C:\Program Files\Udav` to `PATH` yourself |
| Linux, macOS | Runs `sudo cp udav /usr/local/bin`, so run the command in the folder that contains `udav` |

After that it works from any folder:

```bash
udav example.udav
```

## Uninitialization

If you no longer need Udav:

```bash
udav --uninit
```

The command removes the installed copy. The build in the project folder stays.

Next: [how to use the `udav` command](../usage/).

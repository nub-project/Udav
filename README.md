# Udav

<p align='center'>
  <img src='assets/icon.png' alt='Udav icon' style="width:50%">
</p>

## Overview

**Udav** is a playful programming language based on Python, translated into Ukrainian. The idea started as an inside joke: the name "Udav" came from calling Python "Udav". The goal of Udav is to provide a simple and readable syntax for learning and experimentation, while supporting all standard Python modules. Udav code compiles into Python, allowing it to run in a normal Python environment.

## Features

- Python syntax with Ukrainian keywords and built-in names
- Supports all standard Python modules
- `.udav` files can import each other and Python modules
- Object-Oriented Programming (OOP) support
- Error messages in Ukrainian that point at your own lines
- Built-in test blocks and a formatter
- Translation between Udav and Python files in both directions

## Technologies Used

- Python 3.12 or newer, with no third-party dependencies

## Installation

You need Python 3.12 or newer in `PATH`. Download a file of the latest version (4.0.0 or newer) from the [releases page](https://github.com/nub-project/Udav/releases), where `X.Y.Z` is the version number:

| Platform | File | How to install |
| --- | --- | --- |
| Debian, Ubuntu | `udav-vX.Y.Z-linux.deb` | `sudo apt-get install ./udav-vX.Y.Z-linux.deb` |
| Fedora | `udav-vX.Y.Z-linux.rpm` | `sudo dnf install ./udav-vX.Y.Z-linux.rpm` |
| Other Linux | `udav-vX.Y.Z-linux.tar.gz` | Unpack and copy `udav.pyz` to `/usr/local/bin/udav` |
| macOS | `udav-vX.Y.Z-macos.tar.gz` | Unpack and copy `udav.pyz` to `/usr/local/bin/udav` |
| Windows | `udav-vX.Y.Z-windows.zip` | Unpack and add the folder with `udav.cmd` to `PATH` |
| Any, without installing | `udav.pyz` | `python udav.pyz program.udav` (`python3` on Linux and macOS) |

The [installation page](https://nub-project.github.io/Udav/en/getting-started/installation/) has the full steps.

To run Udav from the repository instead, use `python tools/udav.py` in place of `udav`:

```bash
git clone https://github.com/nub-project/Udav.git
cd Udav
python tools/udav.py test/run/greeting_function.udav
```

## Commands

| Command | What it does |
| --- | --- |
| `udav program.udav [arguments...]` | Run a program |
| `udav --check program.udav` | Check the syntax without running |
| `udav test [paths] [--filter text]` | Run the tests of `*.test.udav` files |
| `udav format [paths] [--check\|--stdout]` | Format `.udav` files |
| `udav lsp` | Language server for editors |
| `udav input.udav -o output.py` | Translate Udav to Python |
| `udav input.py -o output.udav` | Translate Python to Udav |
| `udav --version` | Show the version |
| `udav --help` | Show the help |

## Usage

### Syntax Basics

**Comments**

```python
# This is a comment
```

**Printing to the screen**

```python
друкуй("Hello, World!")
```

**Variable declaration**

```python
integer = 10
real = 10.5
text = "String"
flag = правда
```

**User input**

```python
input_string = запитай()
input_int = ціле(запитай())
input_float = дійсне(запитай())
```

**Lists**

```python
int_list = [0, 1]
float_list = [0.5, 1.001]
string_list = ["hello", "world"]
bool_list = [правда, правда, неправда]
```

**Conditionals**

```python
a = 6

якщо a < 5:
    друкуй("less than 5")
а_якщо a > 5 та a < 8:
    друкуй("between 5 and 8")
інакше:
    друкуй("something else")
```

**Loops**

```python
counter = 0
поки counter < 10:
    counter += 1
    друкуй(counter)

для i серед діапазон(10):
    друкуй("Hello, World!")
```

**Functions**

```python
функція hello_world():
    times = ціле(запитай("Enter number of repetitions: "))
    для i серед діапазон(times):
        друкуй("Hello, World!")

hello_world()
```

**OOP**

```python
клас Animal:
    функція __init__(своє, nickname, age):
        своє.nickname = nickname
        своє.age = age

    функція voice(своє):
        кинь NotImplementedError("Method should be implemented in subclasses")


клас Dog(Animal):
    функція voice(своє):
        поверни "Woof!"


клас Cat(Animal):
    функція voice(своє):
        поверни "Meow!"


друкуй(Dog("Rex", 3).voice())
друкуй(Cat("Tom", 2).voice())
```

## Code Examples

**Guess the Number Game**

```python
підключи random

функція game(attempts, random_number):
    для attempt серед діапазон(attempts):
        user_number = ціле(запитай("Enter a number: "))
        якщо user_number < random_number:
            друкуй("The winning number is higher")
        а_якщо user_number > random_number:
            друкуй("The winning number is lower")
        інакше:
            друкуй("You won!")
            поверни
    друкуй("You lost")
    друкуй(f"The winning number: {random_number}")

random_number = random.randrange(1, 10)
attempts = ціле(запитай("How many attempts do you want: "))
game(attempts, random_number)
```

The [tutorial](website/src/content/docs/en/getting-started/tutorial.md) builds a larger program step by step.

## Useful Links

- **Udav IDE**: [NUB_IDE](https://github.com/NikitaBerezhnyj/NUB_IDE)
- **VS Code Extension**: [Udav Language Support](https://github.com/NikitaBerezhnyj/Udav_Language_Support_for_VS_Code)
- **Documentation**: [Udav documentation](https://nub-project.github.io/Udav/en/)

## License & Contribution

- [License](LICENSE) — project license
- [Code of Conduct](CODE_OF_CONDUCT.md) — expected behavior for contributors
- [Contributing Guide](CONTRIBUTING.md) — how to help the project
- [Security Policy](SECURITY.md) — reporting vulnerabilities

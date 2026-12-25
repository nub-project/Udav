---
title: The first program
description: Write and run your first Udav program and read your first error.
---

First [install Udav](/Udav/en/getting-started/installation/). You need two more things:

- A **code editor** or a plain text editor such as Notepad. Save the file in UTF-8 encoding. Word processors like Word will not do.
- A **terminal** (PowerShell on Windows): a window where you type commands as text and run them with the Enter key.

## Hello, world

Create a folder for learning, and in it a file `привіт.udav` ("hello") with one line, which prints "Hello, world!":

```udav run title="привіт.udav"
друкуй("Привіт, світе!")
```

Open a terminal in this folder (the `cd` command moves to another folder) and run:

```bash
udav привіт.udav
```

The program prints:

```text
Привіт, світе!
```

What is written here:

- `друкуй` (`print`) is a **function**, a ready-made command that does something. This one shows text on the screen.
- The parentheses after the name mean "do it". Everything inside them is what the function gets to work with.
- `"Привіт, світе!"` is a **string**, that is, text. It is put in quotes so that Udav does not take the words for commands.

## Ask and answer

A program can ask a question. Replace the contents of the file:

<!-- stdin
Оля
2008
-->

```udav run title="привіт.udav"
прізвисько = запитай("Як вас звати? ")
рік = ціле(запитай("У якому році ви народилися? "))

друкуй("Привіт,", прізвисько)
друкуй("У 2030 році вам буде", 2030 - рік)
```

The program asks "What is your name?" and "In what year were you born?", then greets you and says how old you will be in 2030. Run it again. After each question type the answer and press Enter; here the answers are `Оля` (a name, Olia) and `2008`:

```text
Як вас звати? Оля
У якому році ви народилися? 2008
Привіт, Оля
У 2030 році вам буде 22
```

- `прізвисько = ...` creates a **variable**: a name under which the program remembers a value. `прізвисько` means "nickname", `рік` means "year".
- `запитай` (`input`) shows the question, waits for the answer and returns it as text.
- `ціле` (`int`) turns the text `"2008"` into the number `2008`, which you can calculate with.
- `друкуй` can get several values separated by commas and prints them separated by spaces.

## The first error

Errors are a normal part of programming. Replace the contents of `привіт.udav` with one line that lacks the quote at the end of the text, and run it:

```udav run error title="привіт.udav"
друкуй("Привіт, світе!)
```

```text
  Файл "/проєкт/привіт.udav", рядок 1
    друкуй("Привіт, світе!)
           ^
SyntaxError: рядок не закрито лапкою
```

Udav names the file (`Файл`) and the line number (`рядок`), shows the line itself, points at the place with `^`, and explains in the last line what is wrong: "the string is not closed with a quote". Instead of `/проєкт` you will see the path to your folder. Such an error is called a syntax error: the text does not follow the rules of the language, so the program did not even start. Other kinds of errors are described on the [Errors](/Udav/en/tools/errors/) page.

Next: [the tutorial](/Udav/en/getting-started/tutorial/).

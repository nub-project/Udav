---
title: Editors
description: Errors, go to definition, hover and formatting in your editor, through udav lsp.
sidebar:
  order: 6
---

`udav lsp` is a language server: an editor talks to it over the [Language Server Protocol](https://microsoft.github.io/language-server-protocol/). It checks code the same way `udav --check` does and never runs your program.

| Feature | What you get |
| --- | --- |
| Errors | Syntax errors while you type, also before you save. |
| Go to definition | Variables, functions, classes, `своє.attribute`, also into a neighbouring `.udav` module. |
| File outline | Classes, methods, functions, module variables and tests. |
| Hover | The Python word behind a Ukrainian one, the header and docstring of a function or class. |
| Formatting | The same result as [`udav format`](/Udav/en/tools/format/), `.editorconfig` included. |

While a file has a syntax error, go to definition and the outline answer from the last version that could be read.

There is no completion, no checking of types or names before the run, and no jumping into Python libraries or to attributes of arbitrary objects.

## VS Code

Install the [Udav extension](https://github.com/nub-project/Udav_VS_Code). It runs `udav` from `PATH`; set `udav.path` if the command is somewhere else.

## Other editors

Configure the editor's LSP client to run `udav lsp` for `.udav` files. The server talks over standard input and output.

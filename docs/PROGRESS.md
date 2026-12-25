# Progress notes

Facts for later sessions that the code does not show.

- Only Python 3.14 is installed on the development machine; 3.12 and 3.13 are checked in CI.
- pytest is not installed; use unittest.
- A prototype showed that rewriting `col_offset` in the AST back to original columns, then
  compiling with the `.udav` filename, gives correct carets in tracebacks.
- When the `compile` filename is a real file, CPython quotes a syntax error's line from disk and counts
  the column in it, even if it parsed other text. Tests with a made-up filename do not show this.
- A traceback reads source lines from the file named in `compile`, so the name must be the real path.
- In a self-documenting f-string (`f"{не x=}"`) the echoed text is the translated one (`not x=True`).
  The translator does not handle this.
- `multiprocessing` hangs in a `.udav` program on Windows: the spawned child runs `__main__.__file__`
  with `runpy.run_path`, which reads it as Python. Not handled yet.
- Builtin aliases are real module attributes, so `із пакет підключи список` gets the builtin `list`,
  not a `список.udav` submodule that nothing has imported yet.
- setuptools is not installed here: `pip wheel . --no-build-isolation` fails, the isolated build works.
- Files are checked out with CRLF here (`core.autocrlf`), and `udav format` writes LF by default, so
  `udav format --check test/run` lists every file until the checkout or `.editorconfig` agrees on the
  line endings.

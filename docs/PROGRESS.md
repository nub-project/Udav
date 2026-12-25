# Progress notes

Facts for later sessions that the code does not show.

- Only Python 3.14 is installed, but `uv run --no-project --python 3.12 python -m unittest discover -t . -s test`
  runs the tests on other versions. WSL `Debian` has Python 3.13 for a run on Linux.
- pytest is not installed; use unittest.
- A prototype showed that rewriting `col_offset` in the AST back to original columns, then
  compiling with the `.udav` filename, gives correct carets in tracebacks.
- When the `compile` filename is a real file, CPython quotes a syntax error's line from disk and counts
  the column in it, even if it parsed other text. Tests with a made-up filename do not show this.
- A traceback reads source lines from the file named in `compile`, so the name must be the real path.
- In a self-documenting f-string (`f"{не x=}"`) the echoed text is the translated one (`not x=True`).
  The translator does not handle this.
- `multiprocessing` with the `forkserver` start method (the default on Linux from Python 3.14) still
  fails in a `.udav` program: its children are forked from a server that `processes.py` does not patch.
- Builtin aliases are real module attributes, so `із пакет підключи список` gets the builtin `list`,
  not a `список.udav` submodule that nothing has imported yet.
- `convert.py` resolves scopes on the AST, not with `symtable` as SPEC suggests: `symtable` merges
  comprehensions into the enclosing function and on 3.14 adds annotation scopes.
- setuptools is not installed here: `pip wheel . --no-build-isolation` fails, the isolated build works.
- nfpm is not installed; `VERSION=4.0.0 go run github.com/goreleaser/nfpm/v2/cmd/nfpm@latest package -f nfpm.yaml -p deb -t dist/`
  (or `-p rpm`) builds the packages locally after `tools/build.py`.
- `test/test_docs.py` runs the `udav run` and `bash run` blocks of the `website/` pages and compares
  them with the `text` block that follows; its docstring lists the markers.
- English pages keep the code and output of the Ukrainian ones; only code comments are translated.
- Python 3.12 marks a call in a traceback with `^` only, 3.13+ with `~~~^^`, so a page example must not
  show a traceback frame that is a call.

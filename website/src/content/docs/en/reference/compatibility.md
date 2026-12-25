---
title: Compatibility
description: What stays unchanged, which Python versions are supported and how to move from 3.0.0.
---

## The word table is frozen

Starting with version 4.0.0 the [word table](/Udav/en/reference/keywords/) does not change: no new words are added and existing ones are not renamed. So a name of yours that is not a Udav word today will not become reserved because of a Udav update.

## Python

Python 3.12 or newer is required. Udav does not replace Python but works on top of the installed one, so:

- syntax and libraries of newer Python versions are available only when such a version runs the program;
- changes in Python itself in new versions apply to Udav programs too;
- error texts and the `~^` marks in tracebacks may differ slightly between versions. Do not build program logic on the text of a message.

[Conversion into Python](/Udav/en/tools/convert/) gives an ordinary `.py` file that works without Udav.

## Moving from 3.0.0

Version 4.0.0 is not compatible with 3.0.0:

- the word table is different, so old programs have to be rewritten using the [new one](/Udav/en/reference/keywords/);
- the options `-b`, `--init` and `--uninit` are gone;
- Udav was rewritten in Python: it now needs Python 3.12+ and is installed from the [release files](/Udav/en/getting-started/installation/).

"""Run Udav from the repository without installing it."""

import sys
from pathlib import Path

# Replaces tools/: there `udav` is this script, and programs must not import its neighbours.
sys.path[0] = str(Path(__file__).resolve().parent.parent / "src")

from udav.cli import main

sys.exit(main(sys.argv[1:]))

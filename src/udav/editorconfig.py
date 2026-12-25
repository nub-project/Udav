"""The .editorconfig keys that udav format obeys."""

import os

from udav.formatter import Options


def options_for(path):
    """Read the style of a file from its folder upwards; nearer files win."""
    path = os.path.abspath(path)
    name, folder = os.path.basename(path), os.path.dirname(path)
    properties = {}
    while True:
        root, found = _read(os.path.join(folder, ".editorconfig"), name)
        properties = found | properties
        parent = os.path.dirname(folder)
        if root or parent == folder:
            break
        folder = parent

    tabs = properties.get("indent_style") == "tab"
    size = properties.get("indent_size", "4")
    if size == "tab":
        size = properties.get("tab_width", "4")
    return Options(
        indent="\t" if tabs else " " * int(size),
        end_of_line="\r\n" if properties.get("end_of_line") == "crlf" else "\n",
        insert_final_newline=properties.get("insert_final_newline") != "false",
        trim_trailing_whitespace=properties.get("trim_trailing_whitespace") != "false",
    )


def _read(path, name):
    """Return whether a file says `root = true`, and what it sets for the name."""
    root, properties = False, {}
    preamble, applies = True, False
    try:
        with open(path, encoding="utf-8-sig", errors="replace") as file:
            lines = file.read().split("\n")
    except OSError:
        return root, properties
    for line in map(str.strip, lines):
        if line.startswith(("#", ";")):
            continue
        if line.startswith("[") and line.endswith("]"):
            preamble, applies = False, _matches(line[1:-1], name)
            continue
        key, equals, value = line.partition("=")
        if not equals:
            continue
        key, value = key.strip().lower(), value.strip().lower()
        if preamble:
            root = root or (key == "root" and value == "true")
        elif applies and _is_valid(key, value):
            properties[key] = value
    return root, properties


def _matches(glob, name):
    """Match `*`, `**`, `*.ext` and `*.{a,b}`; a section of another form matches nothing."""
    if glob in ("*", "**"):
        return True
    if not glob.startswith("*."):
        return False
    extensions = glob[2:]
    if extensions.startswith("{") and extensions.endswith("}"):
        extensions = extensions[1:-1]
    return any(name.endswith("." + extension.strip()) for extension in extensions.split(","))


def _is_valid(key, value):
    # An invalid value is dropped, so that it does not hide a valid one from a farther file.
    number = value.isascii() and value.isdigit() and int(value) > 0
    match key:
        case "indent_style":
            return value in ("space", "tab")
        case "indent_size":
            return number or value == "tab"
        case "tab_width":
            return number
        case "end_of_line":
            return value in ("lf", "crlf")
        case "insert_final_newline" | "trim_trailing_whitespace":
            return value in ("true", "false")
    return False

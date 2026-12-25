"""The `тест "назва":` blocks of *.test.udav files."""

import ast

TEST_SUFFIX = ".test.udav"
# No identifier holds a space, so a test function cannot clash with a name of the file.
TEST_PREFIX = "тест "


def build_tests(tree, rows, source, filename):
    """Turn the blocks, translated as `with "назва":` on the given rows, into functions."""
    lines = source.split("\n")

    def error(node, message):
        line = lines[node.lineno - 1]
        offset = len(line.encode()[: node.col_offset].decode()) + 1
        return SyntaxError(message, (filename, node.lineno, offset, line + "\n"))

    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.With) and node.lineno in rows and node not in tree.body:
            raise error(node, "тест можна оголосити лише на верхньому рівні файлу")
        if isinstance(node, ast.Assert):
            _show_values(node)
    for index, node in enumerate(tree.body):
        if not (isinstance(node, ast.With) and node.lineno in rows):
            continue
        name = getattr(node.items[0].context_expr, "value", None)
        if len(node.items) != 1 or node.items[0].optional_vars or not isinstance(name, str):
            raise error(node, 'тест записують так: тест "назва":')
        if name in names:
            raise error(node, f'тест із назвою "{name}" уже є в цьому файлі')
        names.add(name)
        arguments = ast.arguments(
            posonlyargs=[], args=[], kwonlyargs=[], kw_defaults=[], defaults=[]
        )
        function = ast.FunctionDef(
            TEST_PREFIX + name, arguments, node.body, decorator_list=[], type_params=[]
        )
        tree.body[index] = ast.copy_location(function, node)


def _show_values(node):
    """Make a failing `assert a == b` tell both values, evaluating each of them once."""
    test = node.test
    if not (isinstance(test, ast.Compare) and [type(op) for op in test.ops] == [ast.Eq]):
        return

    def keep(name, value):
        return ast.NamedExpr(ast.Name(name, ast.Store()), value)

    def shown(name):
        return ast.FormattedValue(ast.Name(name, ast.Load()), ord("r"))

    if node.msg:
        start = [ast.FormattedValue(node.msg, -1), ast.Constant(" (ліворуч ")]
        end = [ast.Constant(")")]
    else:
        start, end = [ast.Constant("значення не рівні: ліворуч ")], []
    # Not identifiers, so they cannot overwrite anything.
    test.left = keep("@left", test.left)
    test.comparators = [keep("@right", test.comparators[0])]
    node.msg = ast.JoinedStr(
        [*start, shown("@left"), ast.Constant(", праворуч "), shown("@right"), *end]
    )
    ast.fix_missing_locations(node)

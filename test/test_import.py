import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class ImportTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)

    def write(self, name, source, encoding="utf-8"):
        path = self.directory / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source, encoding=encoding)

    def python(self, *args):
        # These would hide a .pyc written for an imported module.
        env = {
            name: value
            for name, value in os.environ.items()
            if name not in ("PYTHONDONTWRITEBYTECODE", "PYTHONPYCACHEPREFIX")
        }
        return subprocess.run(
            [sys.executable, *args],
            capture_output=True,
            encoding="utf-8",
            cwd=self.directory,
            env={**env, "PYTHONPATH": str(ROOT / "src"), "PYTHONIOENCODING": "utf-8"},
            timeout=30,
        )

    def assert_runs(self, source, stdout, name="головна.udav"):
        self.write(name, source)
        args = ("-m", "udav", name) if name.endswith(".udav") else (name,)
        result = self.python(*args)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        self.assertEqual(result.stdout, stdout)

    def test_module(self):
        self.write(
            "модуль.udav",
            "функція f(x):\n    якщо x:\n        поверни довжина(x)\nдрукуй(__name__)\n",
            encoding="utf-8-sig",
        )
        self.assert_runs("підключи модуль\nдрукуй(модуль.f('аб'))\n", "модуль\n2\n")
        self.assert_runs("із модуль підключи f\nдрукуй(f('а'))\n", "модуль\n1\n")

    def test_package(self):
        self.write("пакет/__init__.udav", "x = правда\n")
        self.write("пакет/частина.udav", "y = не правда\n")
        self.assert_runs(
            "підключи пакет.частина\nдрукуй(пакет.x, пакет.частина.y)\n", "True False\n"
        )

    def test_relative_import(self):
        self.write("пакет/__init__.udav", "із .перший підключи значення\n")
        self.write("пакет/перший.udav", "із . підключи другий\nзначення = другий.x\n")
        self.write("пакет/другий.udav", "із .вкладений.третій підключи x\n")
        self.write("пакет/вкладений/третій.udav", "із ..четвертий підключи x\n")
        self.write("пакет/четвертий.udav", "x = 4\n")
        self.assert_runs("із пакет підключи значення\nдрукуй(значення)\n", "4\n")

    def test_from_python_after_import_udav(self):
        self.write("модуль.udav", "x = нічого\n")
        self.write("пакет/__init__.udav", "")
        self.write("пакет/частина.udav", "y = 1\n")
        self.assert_runs(
            "import udav\nimport модуль\nfrom пакет import частина\nprint(модуль.x, частина.y)\n",
            "None 1\n",
            name="головна.py",
        )

    def test_directory_searched_before_import_udav(self):
        self.write("модуль.udav", "x = 1\n")
        self.assert_runs(
            "import importlib.util\n"
            "assert importlib.util.find_spec('модуль') is None\n"
            "import udav\n"
            "import модуль\n"
            "print(модуль.x)\n",
            "1\n",
            name="головна.py",
        )

    def test_python_wins(self):
        self.write("модуль.py", "x = 'py'\n")
        self.write("модуль.udav", "x = 'udav'\n")
        self.write("пакет/__init__.py", "x = 'py'\n")
        self.write("пакет/__init__.udav", "x = 'udav'\n")
        self.assert_runs(
            "підключи модуль, пакет\nдрукуй(модуль.x, пакет.x)\n", "py py\n"
        )

    def test_no_pyc(self):
        self.write("модуль.udav", "x = 1\n")
        self.write("пакет/__init__.udav", "")
        self.write("контроль.py", "")
        self.assert_runs("підключи модуль, пакет, контроль\n", "")
        self.assertEqual(
            [path.name.split(".")[0] for path in self.directory.rglob("*.pyc")], ["контроль"]
        )

    def test_pyc_of_a_removed_python_namesake_is_ignored(self):
        self.write("модуль.py", "x = 'py'\n")
        self.assert_runs("підключи модуль\nдрукуй(модуль.x)\n", "py\n")
        (self.directory / "модуль.py").unlink()
        self.write("модуль.udav", "x = 'udav'\n")
        self.assert_runs("підключи модуль\nдрукуй(модуль.x)\n", "udav\n")


if __name__ == "__main__":
    unittest.main()

import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path

from udav import __version__

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


class BuildTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run([sys.executable, ROOT / "tools" / "build.py"], check=True, timeout=60)

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        shutil.copy(DIST / "udav.pyz", self.directory)

    def run_outside(self, *command):
        # With PYTHONPATH the sources could stand in for what the archive lacks.
        env = {name: value for name, value in os.environ.items() if name != "PYTHONPATH"}
        return subprocess.run(
            command,
            capture_output=True,
            encoding="utf-8",
            cwd=self.directory,
            env=env,
            timeout=30,
        )

    def udav(self, *args):
        return self.run_outside(sys.executable, "udav.pyz", *args)

    def program(self, source, name="програма.udav"):
        (self.directory / name).write_text(source, encoding="utf-8")
        return name

    def test_example(self):
        example = ROOT / "test" / "run" / "greeting_function.udav"
        shutil.copy(example, self.directory)
        result = self.udav(example.name)
        expected = example.with_suffix(".expected").read_text(encoding="utf-8")
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, expected, ""))

    def test_exit_code_and_traceback(self):
        result = self.udav(self.program("друкуй(1 / 0)\n"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("ZeroDivisionError: ділення на нуль", result.stderr)
        self.assertEqual(result.stderr.count('Файл "'), 1, result.stderr)
        self.assertEqual(self.udav("--невідомо").returncode, 2)

    def test_test_blocks(self):
        result = self.udav("test", self.program('тест "два":\n    переконайся 2\n', "a.test.udav"))
        self.assertEqual(
            (result.returncode, result.stdout), (0, "PASS два\n1 пройдено, 0 провалено\n")
        )

    def test_unix_archives(self):
        for target in ("linux", "macos"):
            name = f"udav-v{__version__}-{target}"
            with self.subTest(target), tarfile.open(DIST / f"{name}.tar.gz") as archive:
                modes = {member.name: member.mode for member in archive}
                self.assertEqual(
                    modes,
                    {
                        f"{name}/udav.pyz": 0o755,
                        f"{name}/README.md": 0o644,
                        f"{name}/LICENSE": 0o644,
                    },
                )

    def test_windows_archive(self):
        name = f"udav-v{__version__}-windows"
        with zipfile.ZipFile(DIST / f"{name}.zip") as archive:
            self.assertEqual(
                sorted(archive.namelist()),
                [f"{name}/{file}" for file in ("LICENSE", "README.md", "udav.cmd", "udav.pyz")],
            )
            archive.extractall(self.directory)
        if os.name != "nt":
            return
        program = self.program("підключи sys\nдрукуй(sys.argv[1])\nкинь SystemExit(3)\n")
        result = self.run_outside(self.directory / name / "udav.cmd", program, "їжак і кіт")
        self.assertEqual((result.returncode, result.stdout), (3, "їжак і кіт\n"), result.stderr)


if __name__ == "__main__":
    unittest.main()

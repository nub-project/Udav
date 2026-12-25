import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PROGRAM = """\
підключи multiprocessing як mp

клас Число:
    функція __init__(сам, значення):
        сам.значення = значення

функція квадрат(x):
    поверни Число(x * x)

функція привітай(імʼя):
    друкуй("Привіт,", імʼя, довжина(імʼя), flush=True)
    вкладений = mp.Process(target=друкуй, args=("Вкладений процес",))
    вкладений.start()
    вкладений.join()

якщо __name__ == "__main__":
    # The default of Windows. fork would skip the fix, and forkserver does not run Udav yet.
    mp.set_start_method("spawn")
    процес = mp.Process(target=привітай, args=("їжак",))
    процес.start()
    процес.join()
    друкуй(процес.exitcode, flush=True)
    маючи mp.Pool(2) як пул:
        друкуй([число.значення для число серед пул.map(квадрат, діапазон(4))])
"""

OUTPUT = "Привіт, їжак 4\nВкладений процес\n0\n[0, 1, 4, 9]\n"


class MultiprocessingTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        # An apostrophe and Cyrillic: both go into the command line of a child process.
        self.directory = Path(directory.name, "Пам'ять програм")
        self.directory.mkdir()
        self.program = self.directory / "програма.udav"
        self.program.write_text(PROGRAM, encoding="utf-8")

    def assert_runs(self, *command, **env):
        inherited = {
            name: value
            for name, value in os.environ.items()
            if name not in ("PYTHONPATH", "PYTHONUTF8", "PYTHONIOENCODING")
        }
        # Files, not pipes: a hung child would keep a pipe open after the timeout.
        with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
            process = subprocess.Popen(
                [sys.executable, *command, self.program],
                stdout=stdout,
                stderr=stderr,
                cwd=self.directory,
                env={**inherited, **env},
            )
            try:
                code = process.wait(timeout=60)
            except subprocess.TimeoutExpired:
                _kill_tree(process)
                code = "timeout"
            stdout.seek(0)
            stderr.seek(0)
            output = stdout.read().decode("utf-8").replace("\r\n", "\n")
            errors = stderr.read().decode("utf-8", "replace")
        self.assertEqual((code, output), (0, OUTPUT), errors[-3000:])

    def test_repository_script(self):
        self.assert_runs(ROOT / "tools" / "udav.py")

    def test_installed_command(self):
        # What the script that pip generates for the command does.
        self.assert_runs(
            "-c",
            "import sys; from udav.cli import main; sys.exit(main())",
            PYTHONPATH=str(ROOT / "src"),
        )

    def test_zipapp(self):
        subprocess.run([sys.executable, ROOT / "tools" / "build.py"], check=True, timeout=60)
        shutil.copy(ROOT / "dist" / "udav.pyz", self.directory)
        self.assert_runs("udav.pyz")


def _kill_tree(process):
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(process.pid)], capture_output=True)
    else:
        process.kill()
    process.wait()


if __name__ == "__main__":
    unittest.main()

from tests.test_cli import udav
from tests.test_errors import ProgramTest

PASSING = 'тест "добре":\n    пропусти\n'


class RunnerTest(ProgramTest):
    def write(self, name, source):
        (self.directory / name).parent.mkdir(parents=True, exist_ok=True)
        return super().write(name, source)

    def udav_test(self, *args, **env):
        return udav("test", *args, cwd=self.directory, **env)

    def assert_report(self, result, *lines, code=0):
        self.assertEqual((result.returncode, result.stderr), (code, ""), result.stdout)
        self.assertEqual(result.stdout.splitlines(), list(lines))

    def run_file(self, source, **env):
        self.write("а.test.udav", source)
        return self.udav_test(**env)

    def assert_fails(self, body, reason):
        with self.subTest(body):
            result = self.run_file(f'тест "т":\n    {body}\n')
            self.assert_report(result, f"FAIL т: {reason}", "0 пройдено, 1 провалено", code=1)

    def test_pass_and_fail(self):
        result = self.run_file(
            'функція подвоїти(x):\n    поверни x * 2\n\n'
            'тест "подвоює":\n    переконайся подвоїти(2) == 4\n\n'
            'тест "помиляється":\n    переконайся подвоїти(2) == 5\n\n'
            'тест "далі": переконайся правда\n'
        )
        self.assert_report(
            result,
            "PASS подвоює",
            "FAIL помиляється: рядок 8: значення не рівні: ліворуч 4, праворуч 5",
            "PASS далі",
            "2 пройдено, 1 провалено",
            code=1,
        )

    def test_both_values(self):
        self.assert_fails(
            "переконайся 'a' == 'б', 'літери'",
            "рядок 2: літери (ліворуч 'a', праворуч 'б')",
        )
        self.assert_fails(
            "х = [1].pop; переконайся х() == 2",
            "рядок 2: значення не рівні: ліворуч 1, праворуч 2",
        )

    def test_values_in_a_helper_and_an_imported_module(self):
        self.write("м.udav", "функція перевір():\n    переконайся 1 == 2\n")
        result = self.run_file(
            "із м підключи перевір\n"
            "функція рівні(a, b):\n    переконайся a == b\n"
            'тест "свій": рівні(1, 2)\n'
            'тест "чужий": перевір()\n'
        )
        self.assert_report(
            result,
            "FAIL свій: рядок 3: значення не рівні: ліворуч 1, праворуч 2",
            "FAIL чужий: м.udav, рядок 2: твердження хибне",
            "0 пройдено, 2 провалено",
            code=1,
        )

    def test_reasons(self):
        self.assert_fails("переконайся неправда", "рядок 2: твердження хибне")
        self.assert_fails("переконайся 1 > 2, 'замало'", "рядок 2: замало")
        self.assert_fails("1 / 0", "рядок 2: ZeroDivisionError: ділення на нуль")
        self.assert_fails("кинь RuntimeError('ой')", "рядок 2: RuntimeError: ой")
        self.assert_fails("кинь SystemExit(0)", "рядок 2: тест завершив програму з кодом 0")
        self.assert_fails("видай 1", "у тесті не можна вживати видай")
        self.assert_fails(
            "підключи os; os._exit(0)", "програма завершилася до кінця тесту (код 0)"
        )

    def test_a_test_cannot_disturb_its_report(self):
        for change in ("io, sys; sys.stdout = io.StringIO()", "os; os.chdir('..')"):
            self.assert_fails(
                f"підключи {change}; переконайся 1 == 2",
                "рядок 2: значення не рівні: ліворуч 1, праворуч 2",
            )

    def test_optimized_python_keeps_assertions(self):
        result = self.run_file('тест "т": переконайся неправда\n', PYTHONOPTIMIZE="1")
        self.assertEqual(result.returncode, 1, result.stdout)

    def test_tests_are_isolated(self):
        change = "    переконайся стан == []\n    стан.append(1)\n    os.environ['УДАВ'] = '1'\n"
        result = self.run_file(
            "підключи os\nстан = []\n"
            f'тест "перший":\n{change}'
            f'тест "другий":\n    переконайся "УДАВ" не серед os.environ\n{change}'
        )
        self.assert_report(result, "PASS перший", "PASS другий", "2 пройдено, 0 провалено")

    def test_files_import_their_own_neighbours(self):
        for folder in ("а", "б"):
            self.write(f"{folder}/м.udav", f"назва = '{folder}'\n")
            self.write(
                f"{folder}/м.test.udav",
                f"із м підключи назва\nтест \"{folder}\": переконайся назва == '{folder}'\n",
            )
        self.assert_report(self.udav_test(), "PASS а", "PASS б", "2 пройдено, 0 провалено")

    def test_search(self):
        for name in ("б.test.udav", "тека/глибше/а.test.udav"):
            self.write(name, f'тест "{name}": пропусти\n')
        self.write("не_тест.udav", "кинь RuntimeError\n")
        first, second = "PASS б.test.udav", "PASS тека/глибше/а.test.udav"
        total = "2 пройдено, 0 провалено"
        self.assert_report(self.udav_test(), first, second, total)
        self.assert_report(self.udav_test("тека", "б.test.udav"), second, first, total)

    def test_no_tests(self):
        self.assert_report(self.udav_test(), "0 пройдено, 0 провалено")

    def test_filter(self):
        self.write(
            "а.test.udav",
            'тест "додає числа": пропусти\nтест "віднімає": кинь RuntimeError\n',
        )
        self.assert_report(
            self.udav_test("--filter", "числ"), "PASS додає числа", "1 пройдено, 0 провалено"
        )
        self.assert_report(self.udav_test("--filter", "немає"), "0 пройдено, 0 провалено")

    def test_wrong_calls(self):
        self.write("а.test.udav", PASSING)
        self.write("б.udav", "")
        for args in (["--filter"], ["--інше"], ["немає"], ["б.udav"]):
            with self.subTest(args):
                result = self.udav_test(*args)
                self.assertEqual((result.returncode, result.stdout), (2, ""))
                self.assertIn("udav:", result.stderr)

    def test_running_a_test_file(self):
        path = self.write("а.test.udav", PASSING)
        result = udav(path)
        self.assertEqual(result.returncode, 2)
        self.assertIn("udav test", result.stderr)
        self.assertEqual(udav("--check", path).returncode, 0)

    def test_importing_a_test_file(self):
        self.write("м.test.udav", PASSING)
        program = self.write("програма.udav", "підключи м.test\n")
        for module in (False, True):
            if module:
                self.write("м.udav", "")
            with self.subTest(module=module):
                result = udav(program)
                self.assertEqual(result.returncode, 1)
                self.assertIn("ModuleNotFoundError", result.stderr)
        self.assertIn("тестові файли *.test.udav не імпортуються", result.stderr)

    def test_the_word_is_an_ordinary_name_elsewhere(self):
        result = self.run_file(
            'тест = 1\nтест "т":\n    переконайся тест == 1\n'
        )
        self.assert_report(result, "PASS т", "1 пройдено, 0 провалено")
        program = self.write("програма.udav", 'тест "т":\n    пропусти\n')
        self.assertIn("SyntaxError", udav(program).stderr)

    def test_broken_file_does_not_stop_the_others(self):
        self.write("б.test.udav", PASSING)
        for source, message in (
            ('якщо правда:\n    тест "т": пропусти\n', "лише на верхньому рівні"),
            ('тест "т": пропусти\nтест "т": пропусти\n', "уже є в цьому файлі"),
            ('тест "т" як x: пропусти\n', 'тест записують так: тест "назва":'),
            ('тест b"t": пропусти\n', 'тест записують так: тест "назва":'),
            ('тест "т":\nх = 1\n', "після 'тест' (рядок 1) очікується блок з відступом"),
            ('тест "т"\n    пропусти\n', "SyntaxError"),
        ):
            with self.subTest(source):
                self.write("а.test.udav", source)
                result = self.udav_test()
                self.assertIn(message, result.stderr)
                self.assertEqual(result.returncode, 1)
                lines = result.stdout.splitlines()
                self.assertRegex(lines[0], r"^FAIL .+а\.test\.udav: файл не компілюється$")
                self.assertEqual(lines[1:], ["PASS добре", "1 пройдено, 1 провалено"])

# TODO

## refactor: python core

- [x] refactor: translate Udav source with the Python tokenizer
  - Do: пакет `udav/` (`__init__.py` з `__version__ = "4.0.0.dev0"`, модуль таблиці слів, перекладач), `tests/`, мінімальний `pyproject.toml`. Ключові та м'які ключові слова за SPEC, розділ "Слова мови"; таблиця слів в одному місці. Вбудовані назви перекладач не чіпає.
  - Done when: тести покривають кожне слово, f-рядки (зокрема код після них), коментарі, `до_кінця`, відносний імпорт, `обери`/`випадок` як м'які слова та незмінність номерів рядків.
  - Check: `python -m unittest test.test_translate`
- [x] refactor: run and check programs from the command line
  - Do: `python -m udav файл [аргументи]`, `--check`, `--version`, `--help`; псевдоніми вбудованих назв; коди виходу й UTF-8 за SPEC. Перенести `examples/` на нову таблицю слів, виправити `example_5` і `example_6`. Тести запускають кожен приклад підпроцесом з декодуванням UTF-8: з очікуваним виводом, а приклади з `random` лише зі stdin та перевіркою коду виходу.
  - Done when: багаторядкові програми працюють на Windows, усі приклади проходять тести.
  - Check: `python -m unittest test.test_cli`
- [x] refactor: import udav modules
  - Do: імпорт за SPEC, розділ "Імпорт".
  - Done when: тести покривають модуль, пакет, відносний імпорт, імпорт із Python після `import udav`, пріоритет `.py` та відсутність `.pyc`.
  - Check: `python -m unittest test.test_import`
- [x] refactor: remove the C++ translator
  - Do: видалити `src/`, `CMakeLists.txt`, `.github/workflows/main.yml` (новий реліз-workflow буде окремою задачею); README, CONTRIBUTING під Python.
  - Done when: у репозиторії не лишилося згадок про збірку CMake поза історією.
- [x] docs: describe the new core and word table
  - Do: сторінки `website/` (uk та en) про встановлення з репозиторію, запуск, синтаксис, приклади, ключові слова, обмеження; `website/udav.tmLanguage.json` під нову таблицю.
  - Done when: жодна сторінка не згадує старі слова чи прапорці, сайт збирається.
  - Check: `npm --prefix website run build`

## feat: ukrainian errors

- [x] feat: report runtime errors in Ukrainian on the original source
  - Do: SPEC, "Помилки українською": traceback на `.udav` рядках з відновленими колонками (зокрема в імпортованих модулях), приховані кадри Udav, пояснення для перелічених винятків.
  - Done when: тести перевіряють рядок, позицію `^` і текст для кожного виду винятку, і що невідомий виняток показаний як є.
  - Check: `python -m unittest test.test_errors`
- [x] feat: explain syntax errors in Ukrainian
  - Do: `SyntaxError`, `IndentationError`, `tokenize.TokenError` з оригінальним рядком і позицією; те саме для `--check`.
  - Done when: тести покривають пропущену `:`, незакриті дужку й лапку, неправильний відступ.
  - Check: `python -m unittest test.test_syntax_errors`
- [x] docs: document error messages
  - Do: сторінка про помилки (uk та en) із прикладами реального виводу.
  - Done when: приклади на сторінці збігаються з тим, що друкує програма; сайт збирається.
  - Check: `npm --prefix website run build`

## feat: test blocks

- [x] feat: run test blocks with udav test
  - Do: SPEC, "Тести". Взірець поведінки: `../Nickel/website/src/content/docs/tools/testing.md`.
  - Done when: тести покривають пошук файлів, `--filter`, вивід обох значень, ізоляцію тестів, коди виходу, відмову імпортувати тестовий файл.
  - Check: `python -m unittest test.test_runner`
- [x] docs: document udav test
  - Do: сторінка інструмента (uk та en).
  - Done when: приклади перевірені запуском, сайт збирається.
  - Check: `npm --prefix website run build`

## refactor: nickel-like layout

- [x] refactor: move sources to src and tests to test
  - Do: пакет `udav/` перенести в `src/udav/`, теку `tests/` у `test/` (як `src/` і `test/` у `../Nickel`), через `git mv`. Додати `tools/udav.py`: запуск Udav із репозиторію без встановлення. Оновити `pyproject.toml`, AGENTS.md, README, CONTRIBUTING, сайт (uk та en) і docs/PROGRESS.md там, де згадано старі шляхи чи `python -m udav` із репозиторію.
  - Done when: усі тести проходять з `test/`, `python tools/udav.py examples/example_0.udav` працює, старі шляхи ніде не згадані, крім docs/TODO.md.
  - Check: `python -m unittest discover -t . -s test`

## refactor: test programs

- [x] refactor: move examples to test/run
  - Do: як `test/run/` у `../Nickel`: програми з `examples/` перенести в `test/run/` через `git mv`, дати змістовні назви замість `example_N`, поруч з кожною покласти `<назва>.expected` з очікуваним виводом. Якщо програмі потрібен ввід, він лежить поруч у `<назва>.stdin`. Програми з `random` без `.expected`, для них перевіряється лише код виходу. `test/test_cli.py` бере все з `test/run/`. Оновити AGENTS.md, README та сайт (uk та en): приклади для людей живуть на сайті.
  - Done when: теки `examples/` немає, кожна програма з `test/run/` перевіряється тестом, посилань на `examples/` поза docs/TODO.md не лишилося.
  - Check: `python -m unittest test.test_cli`

## feat: formatter

- [x] feat: format source files with udav format
  - Do: SPEC, "Форматер", разом з `.editorconfig`. Взірець: `../Nickel/src/format.cpp`, `../Nickel/src/editorconfig.cpp`.
  - Done when: тести перевіряють стиль, коментарі, багаторядкові рядки та дужки, f-рядки, кожен ключ `.editorconfig`, ідемпотентність і незмінність AST на всіх прикладах.
  - Check: `python -m unittest test.test_format`
- [x] docs: document udav format
  - Do: сторінка інструмента (uk та en); відформатувати `test/run/`.
  - Done when: `python tools/udav.py format --check test/run` повертає 0, сайт збирається.
  - Check: `python tools/udav.py format --check test/run`

## feat: python conversion

- [x] feat: convert between Udav and Python files
  - Do: SPEC, "Переклад між Udav і Python"; `udav вхід -o вихід`, напрямок за розширенням.
  - Done when: тести перевіряють обидва напрямки, затінення вбудованих назв, `self`/`своє`, конфлікт імен і рівність AST після `.py → .udav → .py` на кількох нетривіальних модулях стандартної бібліотеки, де немає конфлікту.
  - Check: `python -m unittest test.test_convert`
- [x] docs: document conversion
  - Do: сторінка інструмента (uk та en).
  - Done when: приклади перевірені запуском, сайт збирається.
  - Check: `npm --prefix website run build`

## chore: release packages

- [x] chore: build the zipapp and release archives
  - Do: `tools/build.py` створює `dist/udav.pyz` та архіви за SPEC, "Релізи"; `udav.cmd`; `nfpm.yaml` для deb і rpm; `pyproject.toml` з командою `udav`, придатний для pip.
  - Done when: тест збирає пакет і запускає приклад через `dist/udav.pyz` поза репозиторієм.
  - Check: `python -m unittest test.test_build`
- [x] chore: publish releases from main
  - Do: `.github/workflows/release.yml` за схемою `../Nickel/.github/workflows/release.yml` (скіл `ci`): тести на Python 3.12, 3.13, 3.14 та Linux, Windows, macOS; версія з `src/udav/__init__.py`; суфікс `.dev` не випускається. Нічого не пушити.
  - Done when: кроки збірки з workflow відтворюються локально там, де це можливо; YAML коректний.
- [x] docs: document installation from releases
  - Do: сторінка встановлення (uk та en) і README.
  - Done when: кожна платформа з SPEC описана, сайт збирається.
  - Check: `npm --prefix website run build`

## docs: full documentation

- [x] docs: rewrite the getting started and language guide in Ukrainian
  - Do: структура за взірцем `../Nickel/website`: getting-started (встановлення, перша програма, підручник, командний рядок) та language (значення й типи, оператори, рядки, керування потоком, функції, колекції, класи, модулі, винятки). Писати для людини, яка не знає Python.
  - Done when: кожен приклад коду запущений і дає показаний вивід; сайт збирається.
  - Check: `npm --prefix website run build`
- [x] docs: rewrite the tools and reference sections in Ukrainian
  - Do: tools (запуск, тести, форматер, переклад, помилки) та reference (усі слова, відмінності від Python, обмеження, сумісність: таблиця слів заморожена з 4.0.0).
  - Done when: усі команди й ключі з SPEC описані та перевірені; сайт збирається.
  - Check: `npm --prefix website run build`
- [x] docs: translate the documentation to English
  - Do: `website/src/content/docs/en/` відповідає українській версії сторінка в сторінку.
  - Done when: набір сторінок однаковий, сайт збирається.
  - Check: `npm --prefix website run build`
- [ ] chore: set version 4.0.0
  - Do: `__version__ = "4.0.0"`, перевірити README, CONTRIBUTING, SPEC ("Поточний стан").
  - Done when: `udav --version` друкує 4.0.0, усі тести проходять.
  - Check: `python -m unittest discover -t . -s test`

## fix: multiprocessing on windows

- [ ] fix: run multiprocessing in udav programs on Windows
  - Do: дочірній процес виконує `__main__.__file__` через `runpy.run_path` і читає `.udav` як Python, тому програма зависає (docs/PROGRESS.md). Виправити так, щоб працювали `Process` і `Pool` при запуску через `tools/udav.py`, встановлену команду та `udav.pyz`. Прибрати це з обмежень на сайті (uk та en) і з docs/PROGRESS.md.
  - Done when: тест запускає `.udav` програму з `Pool` і `Process` з обмеженням часу та перевіряє вивід; сайт збирається.
  - Check: `python -m unittest test.test_multiprocessing`

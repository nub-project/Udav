---
title: Встановлення
description: Як встановити Udav з релізу на Linux, macOS і Windows.
---

Udav написаний на Python, тож збирати нічого не треба: завантажте файл зі [сторінки релізів](https://github.com/nub-project/Udav/releases). Файли, описані тут, є в релізах від версії 4.0.0. У їхніх назвах `X.Y.Z` означає номер версії.

## Вимоги

Udav працює поверх Python, тому спершу потрібен він. **`PATH`** це список тек, у яких термінал шукає команди.

Python 3.12 або новіший у `PATH`. Перевірте версію командою `python --version` на Windows або `python3 --version` на Linux і macOS.

Додаткові бібліотеки Python ставлять програмою `pip`, а **venv** це окреме оточення з власним набором бібліотек; початківцю ні те, ні інше не потрібне. Udav запускається тим Python, що є в `PATH`, тому в активованому venv програми бачать бібліотеки, встановлені в нього через pip.

## Linux

Пакет для Debian, Ubuntu та похідних:

```bash
sudo apt-get install ./udav-vX.Y.Z-linux.deb
```

Пакет для Fedora та похідних:

```bash
sudo dnf install ./udav-vX.Y.Z-linux.rpm
```

Пакети вимагають системний `python3` версії 3.12 або новішої. На старіших системах вони не встановляться.

На інших дистрибутивах візьміть архів:

```bash
tar -xzf udav-vX.Y.Z-linux.tar.gz
sudo install -m 755 udav-vX.Y.Z-linux/udav.pyz /usr/local/bin/udav
```

## macOS

Системний `python3` може бути старішим за 3.12. Тоді спершу встановіть новіший Python, наприклад з [python.org](https://www.python.org/downloads/). Далі:

```bash
tar -xzf udav-vX.Y.Z-macos.tar.gz
sudo mkdir -p /usr/local/bin
sudo install -m 755 udav-vX.Y.Z-macos/udav.pyz /usr/local/bin/udav
```

## Windows

1. Розпакуйте `udav-vX.Y.Z-windows.zip` у постійну теку.
2. Додайте теку, де лежать `udav.cmd` і `udav.pyz`, до змінної `PATH`.
3. Відкрийте новий термінал.

`udav.cmd` викликає команду `python`, тож вона має бути в `PATH`. Самого лише запускача `py` не досить.

## Лише `udav.pyz`

У релізі є й окремий файл `udav.pyz`. Він працює на кожній з цих систем без встановлення:

```bash
python udav.pyz програма.udav
```

На Linux і macOS пишіть `python3`.

## Перевірка

Збережіть цей рядок у файл `check.udav`:

```udav run title="check.udav"
друкуй("Готово")
```

Виконайте:

```bash
udav --version
udav check.udav
```

Перша команда покаже версію Udav, друга надрукує:

```text
Готово
```

## З репозиторію

```bash
git clone https://github.com/nub-project/Udav.git
cd Udav
python tools/udav.py test/run/greeting_function.udav
```

Команда `python tools/udav.py` працює з кореня репозиторію.

Щоб мати команду `udav`, встановіть клон через pip (бажано у venv):

```bash
pip install .
```

Далі: [перша програма](/Udav/getting-started/first-program/). Якщо ви не встановлювали команду `udav`, а лише клонували репозиторій, пишіть `python tools/udav.py` там, де в документації стоїть `udav`.

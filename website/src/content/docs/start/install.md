---
title: Встановлення
description: Як отримати Udav і запустити першу програму.
---

Udav написаний на Python, тож збирати нічого не треба.

## Вимоги

- Python 3.12 або новіший у `PATH` (команда `python` на Windows, `python3` на Linux і macOS)

## Встановлення з репозиторію

```bash
git clone https://github.com/nub-project/Udav.git
cd Udav
python tools/udav.py test/run/greeting_function.udav
```

Команда `python tools/udav.py` працює з кореня репозиторію.

Щоб мати команду `udav` будь-де, встановіть клон через pip (бажано у venv):

```bash
pip install .
udav --version
```

Далі: [як користуватися Udav](../usage/).

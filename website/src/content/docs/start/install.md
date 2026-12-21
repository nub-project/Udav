---
title: Встановлення
description: Як зібрати компілятор Udav і зробити його доступним з будь-якої теки.
---

Udav складається з компілятора на C++17, який перекладає `.udav` у Python, і самого Python, який виконує результат.

## Вимоги

- Python 3 у `PATH` (команда `python` на Windows, `python3` на Linux і macOS)
- CMake 3.15 або новіший
- компілятор C++17

Готові збірки для Windows, Linux і macOS можна завантажити на сторінці [Releases](https://github.com/nub-project/Udav/releases). Тоді збирати нічого не треба, переходьте до [ініціалізації](#ініціалізація).

## Збирання

```bash
git clone https://github.com/nub-project/Udav.git
cd Udav
mkdir build
cd build
cmake ..
cmake --build . --config Release
```

Виконуваний файл `udav` з'явиться в теці `build` (з Visual Studio: `build/Release`).

## Ініціалізація

Ініціалізація робить `udav` доступним з будь-якої теки.

```bash
./udav --init
```

| Система | Що відбувається |
| --- | --- |
| Windows | Файл копіюється в `C:\Program Files\Udav\udav.exe`. Потрібні права адміністратора, а теку `C:\Program Files\Udav` додайте в `PATH` самі |
| Linux, macOS | Виконується `sudo cp udav /usr/local/bin`, тож запускайте команду в теці, де лежить `udav` |

Після цього працює з будь-якої теки:

```bash
udav приклад.udav
```

## Скасування ініціалізації

Якщо Udav більше не потрібен:

```bash
udav --uninit
```

Команда видаляє встановлену копію. Збірка в теці проєкту лишається.

Далі: [як користуватися командою `udav`](../usage/).

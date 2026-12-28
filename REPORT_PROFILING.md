# Отчёт по профилированию (ЛР 11, этап 3)

Профилировался **исправленный** проект (после этапов 1 и 2). Инструмент: `profiling.py`
(cProfile + pstats + timeit), результаты воспроизводятся командой

```bash
python profiling.py --size 20000
```

Эквивалент из задания для одного режима:
`python -m cProfile -s cumulative main.py -i data/input.json --mode process`.

**Данные.** Реальный `data/input.json` содержит 10 задач - на нём все режимы работают
за доли миллисекунды, а в профиле преобладают `argparse` и `logging`. Для содержательных
выводов добавлен синтетический набор из 20 000 задач (того же формата, `random.Random(42)`).
Фильтры при запуске: `--min-priority 2 --days-left 25` (остаётся 13 480 задач, то есть
запись результата заметна). Вывод в консоль при замерах подавлялся, запись в журнал и
файл результата оставались включёнными.

**Окружение.** Python 3.13.18 (Linux, облачная песочница). Абсолютные цифры на вашей
машине будут другими, соотношения - близкими.

## 1. Топ-5 функций (cProfile, синтетический набор, режим `process`, Python 3.13)

Сортировка по накопленному времени (`cumulative`):

| № | Функция | ncalls | tottime, с | cumtime, с |
|---|---------|--------|-----------|-----------|
| 1 | `main.py:230(main)` | 1 | 0.000 | 0.064 |
| 2 | `main.py:134(load_data)` | 1 | 0.000 | 0.053 |
| 3 | `main.py:116(validate_tasks)` | 1 | 0.026 | 0.042 |
| 4 | `builtins.isinstance` | 140 149 | 0.014 | 0.014 |
| 5 | `json.loads` | 1 | 0.000 | 0.010 |

Сортировка по собственному времени (`tottime`) - что реально «жжёт» процессор:

| № | Функция | ncalls | tottime, с |
|---|---------|--------|-----------|
| 1 | `main.py:116(validate_tasks)` | 1 | 0.026 |
| 2 | `builtins.isinstance` | 140 149 | 0.014 |
| 3 | `json decoder raw_decode` | 1 | 0.010 |
| 4 | `json encoder iterencode` | 1 | 0.007 |
| 5 | `dict.items` | 20 001 | 0.002 |

Функции пакета `tasktracker` (фильтры, `TaskPipeline.process`, `TaskBoard`) в топ-5 не
попали: фильтрация 20 000 задач занимает около 1 мс.

**Важная оговорка про cProfile.** Профайлер добавляет накладные расходы на каждый вызов,
поэтому 140 тысяч мелких вызовов `isinstance` раздувают `validate_tasks` (0.042 с под
профайлером против 0.0065 с без него, см. таблицу 2). Использовать cProfile нужно для
ранжирования функций, а доли времени проверять через timeit.

## 2. Сравнение режимов process / analyze / stats (timeit)

`timeit.repeat`, лучшее из 5 серий по 3 запуска; секунд на один полный запуск `main()`.

| Режим | 10 задач | 20 000 задач |
|-------|----------|--------------|
| process | 0.000741 | 0.025828 |
| analyze | 0.000763 | 0.026707 |
| stats | 0.000494 | 0.021056 |

Разбивка по этапам для 20 000 задач, мс (отдельные замеры timeit без профайлера):

| Этап | мс |
|------|----|
| чтение файла (`read_text`) | 0.28 |
| разбор `json.loads` | 8.29 |
| проверка структуры `validate_tasks` | 6.53 |
| конвейер фильтров (`TaskPipeline.process`) | 1.22 |
| запись результата `save_data` (`indent=2`) | 6.97 |

Выводы:

- Все три режима близки по времени, потому что **общая часть** (загрузка + проверка)
  стоит дороже, чем сами режимы. Разница между ними - это запись результата (`process`,
  `analyze` пишут файл, `stats` - нет) и подсчёт сводки.
- Самый тяжёлый этап - загрузка: `json.loads` + `validate_tasks` дают около 15 мс из
  21-27 мс всего запуска. Запись результата (около 7 мс) - второй по стоимости этап,
  фильтрация - около 1 мс.
- Логирование заметной доли не занимает: на 20 000 задач журнал получает всего
  несколько строк, потому что конвейер и доска задач пишут **количество** задач на шаге,
  а не сами списки (`logging` в топ-5 на большом наборе не попадает; на 10 задачах он
  виден в профиле только потому, что вся программа работает около 1 мс).

## 3. Рекомендации по оптимизации

1. **`validate_tasks`: убрать лишние обращения в цикле** (самая заметная функция
   проекта по собственному времени). Прототип (в проект не внесён): заранее превратить
   `REQUIRED_FIELDS.items()` в кортеж, брать значение через `task[field]` в `try/except
   KeyError` вместо `field not in task` + `task[field]`, а проверку на `bool`
   делать через `type(value) is bool`. Замер на 20 000 задач: 6.8 мс -> 3.9 мс (x1.75).
   Сообщения об ошибках остаются теми же.
2. **Запись результата**: `json.dumps` без `indent` на 13 480 задачах быстрее лишь на
   0.5 мс (4.6 -> 4.1 мс), поэтому менять читаемый формат файла ради скорости не стоит.
3. **Не профилировать на 10 задачах**: на реальном `input.json` весь запуск занимает
   меньше миллисекунды и состоит из разбора аргументов (`argparse`), поэтому реальные
   узкие места видны только на наборе в десятки тысяч задач.

Остальные части (фильтры-замыкания, `TaskPipeline`, `TaskBoard`) оптимизировать не нужно:
вместе они занимают около 5% времени запуска.

## 4. Полный вывод `profiling.py`

### Вывод запуска

```text
Python 3.13.18

======================================================================
НАБОР: data/input.json (10 задач)
======================================================================

--- cProfile, режим process, топ-5 по cumulative ---
         2075 function calls (2063 primitive calls) in 0.002 seconds

   Ordered by: cumulative time
   List reduced from 238 to 5 due to restriction <5>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    0.002    0.002 main.py:230(main)
        1    0.000    0.000    0.001    0.001 main.py:69(parse_args)
        9    0.000    0.000    0.001    0.000 __init__.py:1646(_log)
        9    0.000    0.000    0.000    0.000 argparse.py:1468(add_argument)
        4    0.000    0.000    0.000    0.000 __init__.py:1515(info)


--- то же, сортировка по tottime (собственное время) ---
         2075 function calls (2063 primitive calls) in 0.002 seconds

   Ordered by: internal time
   List reduced from 238 to 5 due to restriction <5>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        9    0.000    0.000    0.000    0.000 argparse.py:1468(add_argument)
        9    0.000    0.000    0.000    0.000 __init__.py:298(__init__)
        3    0.000    0.000    0.000    0.000 {built-in method _io.open}
        9    0.000    0.000    0.000    0.000 argparse.py:162(__init__)
      220    0.000    0.000    0.000    0.000 {built-in method builtins.isinstance}




--- cProfile, режим analyze, топ-5 по cumulative ---
         2254 function calls (2239 primitive calls) in 0.002 seconds

   Ordered by: cumulative time
   List reduced from 247 to 5 due to restriction <5>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    0.002    0.002 main.py:230(main)
        1    0.000    0.000    0.001    0.001 main.py:69(parse_args)
       11    0.000    0.000    0.001    0.000 __init__.py:1646(_log)
        9    0.000    0.000    0.000    0.000 argparse.py:1468(add_argument)
        7    0.000    0.000    0.000    0.000 __init__.py:1503(debug)


--- то же, сортировка по tottime (собственное время) ---
         2254 function calls (2239 primitive calls) in 0.002 seconds

   Ordered by: internal time
   List reduced from 247 to 5 due to restriction <5>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        3    0.000    0.000    0.000    0.000 {built-in method _io.open}
        2    0.000    0.000    0.000    0.000 {method '__exit__' of '_io._IOBase' objects}
       11    0.000    0.000    0.000    0.000 __init__.py:298(__init__)
        9    0.000    0.000    0.000    0.000 argparse.py:1468(add_argument)
      228    0.000    0.000    0.000    0.000 {built-in method builtins.isinstance}




--- cProfile, режим stats, топ-5 по cumulative ---
         1833 function calls (1821 primitive calls) in 0.001 seconds

   Ordered by: cumulative time
   List reduced from 234 to 5 due to restriction <5>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    0.001    0.001 main.py:230(main)
        1    0.000    0.000    0.001    0.001 main.py:69(parse_args)
        6    0.000    0.000    0.000    0.000 __init__.py:1646(_log)
        9    0.000    0.000    0.000    0.000 argparse.py:1468(add_argument)
        4    0.000    0.000    0.000    0.000 __init__.py:1515(info)


--- то же, сортировка по tottime (собственное время) ---
         1833 function calls (1821 primitive calls) in 0.001 seconds

   Ordered by: internal time
   List reduced from 234 to 5 due to restriction <5>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        9    0.000    0.000    0.000    0.000 argparse.py:1468(add_argument)
        7    0.000    0.000    0.000    0.000 {method 'flush' of '_io.TextIOWrapper' objects}
        6    0.000    0.000    0.000    0.000 __init__.py:298(__init__)
      200    0.000    0.000    0.000    0.000 {built-in method builtins.isinstance}
        9    0.000    0.000    0.000    0.000 argparse.py:162(__init__)



--- timeit (лучшее из 5 серий по 3 запуска, секунд на запуск) ---
process  0.000741 c
analyze  0.000763 c
stats    0.000494 c

======================================================================
НАБОР: синтетический набор (20000 задач)
======================================================================

--- cProfile, режим process, топ-5 по cumulative ---
         161992 function calls in 0.064 seconds

   Ordered by: cumulative time
   List reduced from 240 to 5 due to restriction <5>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    0.064    0.064 main.py:230(main)
        1    0.000    0.000    0.053    0.053 main.py:134(load_data)
        1    0.026    0.026    0.042    0.042 main.py:116(validate_tasks)
   140149    0.014    0.000    0.014    0.000 {built-in method builtins.isinstance}
        1    0.000    0.000    0.010    0.010 __init__.py:304(loads)


--- то же, сортировка по tottime (собственное время) ---
         161992 function calls in 0.064 seconds

   Ordered by: internal time
   List reduced from 240 to 5 due to restriction <5>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.026    0.026    0.042    0.042 main.py:116(validate_tasks)
   140149    0.014    0.000    0.014    0.000 {built-in method builtins.isinstance}
        1    0.010    0.010    0.010    0.010 decoder.py:351(raw_decode)
        1    0.007    0.007    0.007    0.007 encoder.py:207(iterencode)
    20001    0.002    0.000    0.002    0.000 {method 'items' of 'dict' objects}




--- cProfile, режим analyze, топ-5 по cumulative ---
         162150 function calls (162147 primitive calls) in 0.064 seconds

   Ordered by: cumulative time
   List reduced from 244 to 5 due to restriction <5>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    0.064    0.064 main.py:230(main)
        1    0.000    0.000    0.053    0.053 main.py:134(load_data)
        1    0.027    0.027    0.044    0.044 main.py:116(validate_tasks)
   140158    0.014    0.000    0.014    0.000 {built-in method builtins.isinstance}
        1    0.000    0.000    0.009    0.009 __init__.py:304(loads)


--- то же, сортировка по tottime (собственное время) ---
         162150 function calls (162147 primitive calls) in 0.064 seconds

   Ordered by: internal time
   List reduced from 244 to 5 due to restriction <5>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.027    0.027    0.044    0.044 main.py:116(validate_tasks)
   140158    0.014    0.000    0.014    0.000 {built-in method builtins.isinstance}
        1    0.009    0.009    0.009    0.009 decoder.py:351(raw_decode)
        1    0.006    0.006    0.006    0.006 encoder.py:207(iterencode)
    20001    0.003    0.000    0.003    0.000 {method 'items' of 'dict' objects}




--- cProfile, режим stats, топ-5 по cumulative ---
         181719 function calls in 0.063 seconds

   Ordered by: cumulative time
   List reduced from 231 to 5 due to restriction <5>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    0.063    0.063 main.py:230(main)
        1    0.000    0.000    0.053    0.053 main.py:134(load_data)
        1    0.027    0.027    0.043    0.043 main.py:116(validate_tasks)
   140130    0.014    0.000    0.014    0.000 {built-in method builtins.isinstance}
        1    0.000    0.000    0.009    0.009 __init__.py:304(loads)


--- то же, сортировка по tottime (собственное время) ---
         181719 function calls in 0.063 seconds

   Ordered by: internal time
   List reduced from 231 to 5 due to restriction <5>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.027    0.027    0.043    0.043 main.py:116(validate_tasks)
   140130    0.014    0.000    0.014    0.000 {built-in method builtins.isinstance}
        1    0.009    0.009    0.009    0.009 decoder.py:351(raw_decode)
        1    0.005    0.005    0.008    0.008 analyzer.py:44(summary)
    20054    0.002    0.000    0.002    0.000 {method 'get' of 'dict' objects}



--- timeit (лучшее из 5 серий по 3 запуска, секунд на запуск) ---
process  0.025828 c
analyze  0.026707 c
stats    0.021056 c
```

#!/usr/bin/env bash
# Примеры запуска утилиты (из корня проекта): bash examples/demo_usage.sh

python main.py --help

# режим process: фильтры по приоритету и статусу
python main.py -i data/input.json -m process --min-priority 4 --status open

# режим process с подробным выводом (DEBUG: шаги каждого фильтра в консоли)
python main.py -i data/input.json -m process --min-priority 4 \
    --status open --days-left 5 -v

# режим analyze: история операций и размер доски
python main.py -i data/input.json -m analyze --min-priority 2 --status open

# режим stats: сводная статистика
python main.py -i data/input.json -m stats

# --- негативные сценарии (коды выхода: 1, 1, 0 + предупреждение, 3) ---
python main.py -i missing.json; echo "код: $?"          # нет файла -> 1
python main.py -i data/; echo "код: $?"                 # это папка -> 1
echo "" > data/empty.json
python main.py -i data/empty.json; echo "код: $?"       # пусто -> 0 + warning
echo "{ битый json" > data/broken.json
python main.py -i data/broken.json; echo "код: $?"      # битый формат -> 3

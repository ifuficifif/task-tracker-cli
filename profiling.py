"""Профилирование task-tracker-cli: cProfile (топ функций) и timeit (время режимов).

Запуск:
    python profiling.py                 # на data/input.json и на большом наборе
    python profiling.py --size 50000    # размер большого набора
    python -m cProfile -s cumulative main.py -i data/input.json --mode process

Результаты cProfile можно сохранить в *.prof (в .gitignore) флагом --save.
"""

import argparse
import contextlib
import cProfile
import io
import json
import pstats
import random
import sys
import tempfile
import timeit
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import main as cli  # noqa: E402

MODES = ("process", "analyze", "stats")
# мягкие фильтры: на выходе остаётся большая часть задач, запись результата заметна
FILTER_ARGS = ["--min-priority", "2", "--days-left", "25"]


def make_dataset(path: Path, size: int) -> None:
    """Генерирует size задач в том же формате, что data/input.json."""
    rnd = random.Random(42)
    statuses = ["open", "in_progress", "done"]
    tasks = [{"n": f"task-{i}", "priority": rnd.randint(1, 5),
              "status": rnd.choice(statuses), "days_left": rnd.randint(0, 30)}
             for i in range(size)]
    path.write_text(json.dumps(tasks, ensure_ascii=False), encoding="utf-8")


def run_mode(mode: str, input_path: Path, output_path: Path) -> int:
    """Один запуск CLI без вывода в консоль (stdout и stderr подавлены)."""
    argv = ["-i", str(input_path), "-o", str(output_path), "-m", mode,
            *FILTER_ARGS]
    sink = io.StringIO()
    with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
        return cli.main(argv)


def profile_mode(mode, input_path, output_path, top, save):
    argv = ["-i", str(input_path), "-o", str(output_path), "-m", mode,
            *FILTER_ARGS]
    sink = io.StringIO()
    profiler = cProfile.Profile()
    with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
        profiler.enable()
        cli.main(argv)
        profiler.disable()
    if save:
        profiler.dump_stats(str(ROOT / f"profile_{mode}.prof"))
    out = io.StringIO()
    stats = pstats.Stats(profiler, stream=out).strip_dirs()
    stats.sort_stats("cumulative").print_stats(top)
    out.write("--- то же, сортировка по tottime (собственное время) ---\n")
    stats.sort_stats("tottime").print_stats(top)
    return out.getvalue()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--size", type=int, default=20000,
                        help="размер большого набора (по умолчанию 20000)")
    parser.add_argument("--repeat", type=int, default=5)
    parser.add_argument("--number", type=int, default=3)
    parser.add_argument("--top", type=int, default=5)
    parser.add_argument("--save", action="store_true",
                        help="сохранить profile_<mode>.prof")
    args = parser.parse_args()

    print(f"Python {sys.version.split()[0]}")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        big = tmp / "big.json"
        make_dataset(big, args.size)
        datasets = [(f"data/input.json ({len(json.loads((ROOT / 'data' / 'input.json').read_text()))} задач)",
                     ROOT / "data" / "input.json"),
                    (f"синтетический набор ({args.size} задач)", big)]
        out = tmp / "out.json"

        for title, path in datasets:
            print("\n" + "=" * 70)
            print("НАБОР:", title)
            print("=" * 70)
            for mode in MODES:
                print(f"\n--- cProfile, режим {mode}, топ-{args.top} по "
                      f"cumulative ---")
                print(profile_mode(mode, path, out, args.top, args.save
                                   and path is big))
            print("--- timeit (лучшее из %d серий по %d запуска, секунд на "
                  "запуск) ---" % (args.repeat, args.number))
            for mode in MODES:
                times = timeit.repeat(lambda m=mode: run_mode(m, path, out),
                                      repeat=args.repeat, number=args.number)
                best = min(times) / args.number
                print(f"{mode:8s} {best:.6f} c")


if __name__ == "__main__":
    main()

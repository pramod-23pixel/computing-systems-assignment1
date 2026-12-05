"""
Mission 3, Option 2: Can multiple threads make a program faster?

The same total amount of work is done three ways:
  1. sequentially (one thread),
  2. split across N threads (ThreadPoolExecutor),
  3. split across N processes (ProcessPoolExecutor) - a control that shows what
     true parallel execution on several CPU cores looks like.

Two kinds of workload are tested:
  * CPU-bound : counting primes by trial division (pure Python computation)
  * I/O-bound : tasks that mostly wait (time.sleep stands in for waiting on a
                disk, network or other device - the CPU is idle while waiting)

Every configuration is repeated REPEATS times and the median time is reported.
Results are written to results.csv (every run) and summary.csv (medians).

Run:  python threads_benchmark.py
"""
import csv
import os
import platform
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

REPEATS = 5
WORKER_COUNTS = [2, 4, 8]

# CPU-bound workload: count primes in 8 equal ranges (total work is fixed)
CPU_LIMIT = 400_000
CPU_CHUNKS = 8

# I/O-bound workload: 16 tasks that each wait 0.25 s
IO_TASKS = 16
IO_WAIT_S = 0.25


def count_primes(bounds):
    lo, hi = bounds
    count = 0
    for n in range(max(lo, 2), hi):
        is_prime = True
        d = 2
        while d * d <= n:
            if n % d == 0:
                is_prime = False
                break
            d += 1
        if is_prime:
            count += 1
    return count


def cpu_chunks():
    step = CPU_LIMIT // CPU_CHUNKS
    return [(i * step, (i + 1) * step) for i in range(CPU_CHUNKS)]


def wait_task(_):
    time.sleep(IO_WAIT_S)      # thread blocks; it is not using the CPU
    return 1


def run_sequential(func, items):
    return [func(x) for x in items]


def run_pool(pool_cls, workers, func, items):
    with pool_cls(max_workers=workers) as pool:
        return list(pool.map(func, items))


def timed(fn, *args):
    t = time.perf_counter()
    out = fn(*args)
    return time.perf_counter() - t, out


def main():
    gil = getattr(sys, "_is_gil_enabled", lambda: True)()
    print(f"Python {sys.version.split()[0]} | {platform.platform()} | "
          f"logical CPUs = {os.cpu_count()} | GIL enabled = {gil}")
    here = os.path.dirname(os.path.abspath(__file__))
    rows = []

    workloads = {
        "cpu_bound": (count_primes, cpu_chunks()),
        "io_bound": (wait_task, list(range(IO_TASKS))),
    }
    for wname, (func, items) in workloads.items():
        configs = [("sequential", 1, None)]
        configs += [("threads", n, ThreadPoolExecutor) for n in WORKER_COUNTS]
        configs += [("processes", n, ProcessPoolExecutor) for n in WORKER_COUNTS]
        expected = None
        for mode, n, cls in configs:
            for r in range(1, REPEATS + 1):
                if cls is None:
                    secs, out = timed(run_sequential, func, items)
                else:
                    secs, out = timed(run_pool, cls, n, func, items)
                total = sum(out)
                if expected is None:
                    expected = total
                assert total == expected, "results differ between modes!"
                rows.append({"workload": wname, "mode": mode, "workers": n,
                             "run": r, "seconds": round(secs, 4), "result": total})
                print(f"{wname:9} {mode:10} workers={n} run={r} time={secs:.3f}s result={total}")

    with open(os.path.join(here, "results.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    summary = []
    for wname in workloads:
        base = statistics.median(r["seconds"] for r in rows
                                 if r["workload"] == wname and r["mode"] == "sequential")
        keys = sorted({(r["mode"], r["workers"]) for r in rows if r["workload"] == wname},
                      key=lambda k: (["sequential", "threads", "processes"].index(k[0]), k[1]))
        for mode, n in keys:
            times = [r["seconds"] for r in rows
                     if r["workload"] == wname and r["mode"] == mode and r["workers"] == n]
            med = statistics.median(times)
            summary.append({"workload": wname, "mode": mode, "workers": n,
                            "median_s": round(med, 3), "min_s": round(min(times), 3),
                            "max_s": round(max(times), 3),
                            "speedup_vs_sequential": round(base / med, 2)})
    with open(os.path.join(here, "summary.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]))
        w.writeheader()
        w.writerows(summary)

    print("\nSUMMARY (median of", REPEATS, "runs)")
    print(f"{'workload':10}{'mode':12}{'workers':>8}{'median s':>10}{'speedup':>9}")
    for s in summary:
        print(f"{s['workload']:10}{s['mode']:12}{s['workers']:>8}{s['median_s']:>10}{s['speedup_vs_sequential']:>9}")


if __name__ == "__main__":
    main()

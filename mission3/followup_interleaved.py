"""
Follow-up experiment (run 2) for Mission 3.

Run 1 showed large run-to-run variation (sequential CPU-bound: 1.38 s to 2.30 s)
and an unexpected 1.87x 'speed-up' for 2 threads. To test whether that came from
threading or from where Windows placed the work, this run:
  * interleaves the modes in a shuffled order (so power state / core placement
    changes affect every mode equally), 12 repeats each;
  * records wall-clock time AND total CPU time used by the process
    (time.process_time) - with the GIL, threads cannot use more than ~1 CPU-second
    per wall-second.
Run:  python followup_interleaved.py
"""
import csv, os, random, statistics, sys, time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from threads_benchmark import count_primes, cpu_chunks

REPEATS = 12
MODES = [("sequential", 1), ("threads", 2), ("threads", 4), ("processes", 4)]


def run(mode, n, items):
    if mode == "sequential":
        return [count_primes(x) for x in items]
    cls = ThreadPoolExecutor if mode == "threads" else ProcessPoolExecutor
    with cls(max_workers=n) as pool:
        return list(pool.map(count_primes, items))


def main():
    random.seed(42)
    items = cpu_chunks()
    order = [m for m in MODES for _ in range(REPEATS)]
    random.shuffle(order)
    rows = []
    for i, (mode, n) in enumerate(order, 1):
        w0, c0 = time.perf_counter(), time.process_time()
        total = sum(run(mode, n, items))
        wall, cpu = time.perf_counter() - w0, time.process_time() - c0
        rows.append({"seq": i, "mode": mode, "workers": n, "wall_s": round(wall, 4),
                     "cpu_s_this_process": round(cpu, 4), "result": total})
        print(f"{i:3} {mode:10} n={n} wall={wall:.3f}s cpu(this process)={cpu:.3f}s")
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "followup_results.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("\nmode        workers  median_wall  min_wall  max_wall  median_cpu(this process)")
    for mode, n in MODES:
        r = [x for x in rows if x["mode"] == mode and x["workers"] == n]
        wl = [x["wall_s"] for x in r]; cp = [x["cpu_s_this_process"] for x in r]
        print(f"{mode:12}{n:7}{statistics.median(wl):12.3f}{min(wl):10.3f}{max(wl):10.3f}{statistics.median(cp):14.3f}")


if __name__ == "__main__":
    main()

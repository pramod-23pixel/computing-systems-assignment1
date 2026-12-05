"""Times the sequential CPU-bound task once. Started by run_followup.cmd with
'start /affinity' so Windows may only use one chosen logical processor."""
import sys, time
from threads_benchmark import count_primes, cpu_chunks
t = time.perf_counter()
total = sum(count_primes(x) for x in cpu_chunks())
print(f"{sys.argv[1]},{time.perf_counter() - t:.3f},{total}")

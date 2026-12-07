import sys
import json
import time
import psutil
import subprocess

from statistics import mean
from time import perf_counter

RUNS = 3

METHODS = {
    "Python Generator": "generator_processing",
    "Pandas Chunksize": "pandas_processing",
    "DuckDB": "duckdb_processing"
}


def benchmark(module):

    code = (
        "import sys; "
        "sys.path.insert(0, 'src'); "
        f"from {module} import aggregate_sales, FILE_PATH; "
        "aggregate_sales(FILE_PATH)"
    )

    start = perf_counter()

    process = subprocess.Popen(
        [sys.executable, "-c", code]
    )

    ps_process = psutil.Process(process.pid)

    peak_memory = 0

    while process.poll() is None:

        try:
            memory = ps_process.memory_info().rss
            peak_memory = max(peak_memory, memory)

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

        time.sleep(0.01)

    if process.wait() != 0:
        raise RuntimeError(f"{module} failed")

    return (
        perf_counter() - start,
        peak_memory / 1024**2
    )


def main():

    results = []

    for name, module in METHODS.items():

        times = []
        memories = []

        for run in range(RUNS):

            duration, memory = benchmark(module)

            times.append(duration)
            memories.append(memory)

            print(
                f"{name} | Run {run + 1} | "
                f"{duration:.4f} s | {memory:.2f} MiB"
            )

        results.append({
            "method": name,
            "average_seconds": mean(times),
            "average_peak_memory_mib": mean(memories),
            "maximum_memory_mib": max(memories)
        })

    print("\n========== BENCHMARK RESULTS ==========")

    for item in results:

        print(
            f"{item['method']:<20} "
            f"{item['average_seconds']:>10.4f} s "
            f"{item['maximum_memory_mib']:>10.2f} MiB"
        )

    with open(
        "results/method_benchmark.json",
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(results, f, indent=4)


if __name__ == "__main__":
    main()
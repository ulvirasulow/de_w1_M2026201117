import json
import pandas as pd

from pathlib import Path
from time import perf_counter
from statistics import mean

RUNS = 3

FILES = {
    "CSV": "data/sales_2026201117.csv",
    "JSON Lines": "data/sales.jsonl",
    "Parquet Snappy": "data/sales_snappy.parquet",
    "Parquet ZSTD": "data/sales_zstd.parquet"
}


def read_file(path, columns=None):

    if path.endswith(".csv"):
        return pd.read_csv(path, usecols=columns, dtype=str)

    if path.endswith(".jsonl"):
        df = pd.read_json(path, lines=True)
        return df[columns] if columns else df

    return pd.read_parquet(path, columns=columns)


def benchmark(path, columns=None):

    times = []

    for _ in range(RUNS):

        start = perf_counter()

        df = read_file(path, columns)

        times.append(perf_counter() - start)

        del df

    return mean(times)


def main():

    with open("results/conversion_metrics.json", encoding="utf-8") as f:
        conversion = json.load(f)

    write_times = {
        item["format"]: item["average_write_seconds"]
        for item in conversion["results"]
    }

    results = []

    for name, path in FILES.items():

        result = {
            "format": name,
            "size_mb": Path(path).stat().st_size / 1_000_000,
            "write_seconds": write_times.get(name),
            "full_read_seconds": benchmark(path),
            "amount_read_seconds": benchmark(path, ["amount"])
        }

        results.append(result)

    df = pd.DataFrame(results)

    print("\n========== FORMAT BENCHMARK ==========")
    print(df.round(4).to_string(index=False))

    df.to_json(
        "results/format_benchmark.json",
        orient="records",
        indent=4
    )


if __name__ == "__main__":
    main()
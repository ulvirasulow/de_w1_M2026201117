import json
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from pathlib import Path
from time import perf_counter
from statistics import mean

from data_cleaning import clean_amount


# Configuration
SOURCE_FILE = Path("data/sales_2026201117.csv")
OUTPUT_DIR = Path("data")
RESULTS_DIR = Path("results")

CHUNK_SIZE = 100_000
BENCHMARK_RUNS = 3


# Output files
JSONL_FILE = OUTPUT_DIR / "sales.jsonl"
SNAPPY_FILE = OUTPUT_DIR / "sales_snappy.parquet"
ZSTD_FILE = OUTPUT_DIR / "sales_zstd.parquet"


# Parquet schema
SCHEMA = pa.schema([
    pa.field("id", pa.int64()),
    pa.field("category", pa.string()),
    pa.field("store", pa.string()),
    pa.field("amount", pa.decimal128(18, 2)),
    pa.field("sold_at", pa.date32())
])


def read_clean_chunks():

    chunks = pd.read_csv(
        SOURCE_FILE,
        chunksize=CHUNK_SIZE,
        dtype=str,
        keep_default_na=False,
        encoding="utf-8"
    )

    for chunk in chunks:

        # Normalize decimal separator
        chunk["amount"] = chunk["amount"].map(
            lambda value: clean_amount(value)[0]
        )

        # Reject unrecoverable values
        chunk = chunk.dropna(
            subset=["amount"]
        ).copy()

        # Convert data types
        chunk["id"] = chunk["id"].astype("int64")

        chunk["sold_at"] = pd.to_datetime(
            chunk["sold_at"],
            format="%Y-%m-%d"
        ).dt.date

        yield chunk


def convert_to_jsonl(output_path):

    total_rows = 0

    with output_path.open(
        "w",
        encoding="utf-8",
        newline="\n"
    ) as file:

        for chunk in read_clean_chunks():

            json_chunk = chunk.copy()

            # Store amount as JSON number
            json_chunk["amount"] = (
                json_chunk["amount"].astype(float)
            )

            # Store date as ISO string
            json_chunk["sold_at"] = (
                json_chunk["sold_at"].astype(str)
            )

            content = json_chunk.to_json(
                orient="records",
                lines=True,
                force_ascii=False,
                double_precision=15
            )

            file.write(content)

            if content and not content.endswith("\n"):
                file.write("\n")

            total_rows += len(chunk)

    return total_rows


def convert_to_parquet(output_path, compression):

    total_rows = 0

    with pq.ParquetWriter(
        output_path,
        schema=SCHEMA,
        compression=compression
    ) as writer:

        for chunk in read_clean_chunks():

            table = pa.Table.from_pandas(
                chunk,
                schema=SCHEMA,
                preserve_index=False
            )

            writer.write_table(table)

            total_rows += table.num_rows

    return total_rows


def benchmark_conversion(name, path, function):

    execution_times = []
    row_counts = []

    print(f"\n========== {name} ==========")

    for run in range(1, BENCHMARK_RUNS + 1):

        start_time = perf_counter()

        row_count = function()

        elapsed_time = perf_counter() - start_time

        execution_times.append(elapsed_time)
        row_counts.append(row_count)

        print(
            f"Run {run}: "
            f"{elapsed_time:.4f} seconds"
        )

    if len(set(row_counts)) != 1:
        raise ValueError(
            "Row counts differ between benchmark runs"
        )

    file_size = path.stat().st_size / 1_000_000
    average_time = mean(execution_times)

    print(f"Rows written: {row_counts[0]:,}")
    print(f"File size: {file_size:.4f} MB")
    print(f"Average write time: {average_time:.4f} s")

    return {
        "format": name,
        "file": str(path),
        "rows": row_counts[0],
        "size_mb": file_size,
        "write_times_seconds": execution_times,
        "average_write_seconds": average_time
    }


def main():

    OUTPUT_DIR.mkdir(exist_ok=True)
    RESULTS_DIR.mkdir(exist_ok=True)

    results = []

    # JSON Lines
    results.append(
        benchmark_conversion(
            "JSON Lines",
            JSONL_FILE,
            lambda: convert_to_jsonl(JSONL_FILE)
        )
    )

    # Parquet Snappy
    results.append(
        benchmark_conversion(
            "Parquet Snappy",
            SNAPPY_FILE,
            lambda: convert_to_parquet(
                SNAPPY_FILE,
                "snappy"
            )
        )
    )

    # Parquet ZSTD
    results.append(
        benchmark_conversion(
            "Parquet ZSTD",
            ZSTD_FILE,
            lambda: convert_to_parquet(
                ZSTD_FILE,
                "zstd"
            )
        )
    )

    # Verify row counts across formats
    if len({item["rows"] for item in results}) != 1:
        raise ValueError(
            "Output formats have different row counts"
        )

    # Original CSV size
    csv_size = SOURCE_FILE.stat().st_size / 1_000_000

    for result in results:

        result["size_reduction_percent"] = (
            1 - result["size_mb"] / csv_size
        ) * 100

    # Save benchmark results
    result_path = RESULTS_DIR / "conversion_metrics.json"

    with result_path.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            {
                "student_id": "M2026201117",
                "generator_seed": 2026201117,
                "source_file": str(SOURCE_FILE),
                "source_size_mb": csv_size,
                "chunk_size": CHUNK_SIZE,
                "benchmark_runs": BENCHMARK_RUNS,
                "results": results
            },
            file,
            indent=4,
            ensure_ascii=False
        )

    # Summary
    print("\n========== CONVERSION SUMMARY ==========")

    print(f"Original CSV size: {csv_size:.4f} MB\n")

    print(
        f"{'Format':<20}"
        f"{'Size (MB)':>14}"
        f"{'Write (s)':>14}"
        f"{'Reduction (%)':>17}"
    )

    print("-" * 65)

    for result in results:

        print(
            f"{result['format']:<20}"
            f"{result['size_mb']:>14.4f}"
            f"{result['average_write_seconds']:>14.4f}"
            f"{result['size_reduction_percent']:>17.2f}"
        )

    print("\nAll output row counts are equal.")
    print(f"Metrics saved to: {result_path}")
    print("File conversion completed successfully.")


if __name__ == "__main__":
    main()

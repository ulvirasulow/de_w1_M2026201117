import csv
import tracemalloc

from pathlib import Path
from time import perf_counter
from collections import defaultdict
from decimal import Decimal

from data_cleaning import clean_amount


FILE_PATH = Path("data/sales_2026201117.csv")


def read_sales(file_path):

    with file_path.open(
        mode="r",
        encoding="utf-8",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:
            yield row


def aggregate_sales(file_path):

    results = defaultdict(Decimal)

    total_rows = 0
    corrected_rows = 0
    rejected_rows = 0

    recovered_amount = Decimal("0")

    for row in read_sales(file_path):

        total_rows += 1

        amount, was_corrected = clean_amount(
            row["amount"]
        )

        if amount is None:

            rejected_rows += 1
            continue

        if was_corrected:

            corrected_rows += 1
            recovered_amount += amount

        key = (
            row["category"],
            row["store"]
        )

        results[key] += amount

    return {
        "aggregation": dict(results),
        "total_rows": total_rows,
        "corrected_rows": corrected_rows,
        "rejected_rows": rejected_rows,
        "recovered_amount": recovered_amount
    }


def main():

    tracemalloc.start()

    start_time = perf_counter()

    result = aggregate_sales(FILE_PATH)

    execution_time = perf_counter() - start_time

    current_memory, peak_memory = (
        tracemalloc.get_traced_memory()
    )

    tracemalloc.stop()

    print("\n========== GENERATOR RESULTS ==========")

    print(
        f"{'Category':<15}"
        f"{'Store':<25}"
        f"{'Total amount':>18}"
    )

    print("-" * 58)

    for (category, store), amount in sorted(
        result["aggregation"].items()
    ):

        print(
            f"{category:<15}"
            f"{store:<25}"
            f"{amount:>18,.2f}"
        )

    total_amount = sum(
        result["aggregation"].values(),
        Decimal("0")
    )

    print("\n========== DATA QUALITY ==========")

    print(f"Total rows: {result['total_rows']:,}")
    print(f"Corrected rows: {result['corrected_rows']:,}")
    print(f"Rejected rows: {result['rejected_rows']:,}")

    print(
        f"Recovered amount: "
        f"{result['recovered_amount']:,.2f}"
    )

    print(
        f"Aggregation groups: "
        f"{len(result['aggregation'])}"
    )

    print(f"Total amount: {total_amount:,.2f}")

    print("\n========== PERFORMANCE ==========")

    print(f"Execution time: {execution_time:.4f} seconds")

    print(
        f"Current memory: "
        f"{current_memory / 1024**2:.4f} MiB"
    )

    print(
        f"Peak memory: "
        f"{peak_memory / 1024**2:.4f} MiB"
    )


if __name__ == "__main__":
    main()
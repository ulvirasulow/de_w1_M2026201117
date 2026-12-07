import csv

from pathlib import Path
from collections import Counter
from decimal import Decimal, InvalidOperation

FILE_PATH = Path("data/sales_2026201117.csv")


def inspect_data():

    total_rows = 0
    invalid_amount_count = 0
    comma_store_count = 0

    categories = Counter()
    stores = Counter()
    invalid_examples = []

    with FILE_PATH.open(
        mode="r",
        encoding="utf-8",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        print("Columns:", reader.fieldnames)

        for row in reader:

            total_rows += 1

            categories[row["category"]] += 1
            stores[row["store"]] += 1

            if "," in row["store"]:
                comma_store_count += 1

            try:
                Decimal(row["amount"])

            except InvalidOperation:

                invalid_amount_count += 1

                if len(invalid_examples) < 10:
                    invalid_examples.append(row["amount"])

    file_size = FILE_PATH.stat().st_size / 1_000_000

    print("\n========== DATASET PROFILING ==========")

    print(f"Total rows: {total_rows:,}")
    print(f"File size: {file_size:.2f} MB")
    print(f"Unique categories: {len(categories)}")
    print(f"Unique stores: {len(stores)}")
    print(f"Invalid amount count: {invalid_amount_count:,}")
    print(f"Stores containing comma: {comma_store_count:,}")

    print(
        f"Invalid amount percentage: "
        f"{invalid_amount_count / total_rows * 100:.4f}%"
    )

    print("\n========== CATEGORIES ==========")

    for category, count in categories.items():
        print(f"{category}: {count:,}")

    print("\n========== STORES ==========")

    for store, count in stores.items():
        print(f"{store}: {count:,}")

    print("\n========== INVALID EXAMPLES ==========")

    for value in invalid_examples:
        print(value)


if __name__ == "__main__":
    inspect_data()
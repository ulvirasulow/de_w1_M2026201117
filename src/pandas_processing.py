import pandas as pd

from pathlib import Path
from decimal import Decimal
from collections import defaultdict
from data_cleaning import clean_amount

FILE_PATH = Path("data/sales_2026201117.csv")
CHUNK_SIZE = 100_000


def aggregate_sales(file_path):

    results = defaultdict(Decimal)

    corrected_rows = 0
    rejected_rows = 0
    total_rows = 0
    recovered_amount = Decimal("0")

    chunks = pd.read_csv(
        file_path,
        chunksize=CHUNK_SIZE,
        dtype=str,
        keep_default_na=False
    )

    for chunk in chunks:

        total_rows += len(chunk)

        parsed = chunk["amount"].map(clean_amount)

        amounts = parsed.map(lambda x: x[0])
        corrected = parsed.map(lambda x: x[1])

        corrected_rows += int(corrected.sum())
        rejected_rows += int(amounts.isna().sum())

        recovered_amount += sum(
            amounts[corrected],
            Decimal("0")
        )

        chunk["amount"] = amounts

        chunk = chunk.dropna(subset=["amount"])

        grouped = chunk.groupby(
            ["category", "store"]
        )["amount"].sum()

        for key, amount in grouped.items():
            results[key] += amount

    return {
        "aggregation": dict(results),
        "total_rows": total_rows,
        "corrected_rows": corrected_rows,
        "rejected_rows": rejected_rows,
        "recovered_amount": recovered_amount
    }


if __name__ == "__main__":

    result = aggregate_sales(FILE_PATH)

    for key, value in sorted(result["aggregation"].items()):
        print(key, value)

    print("Total rows:", result["total_rows"])
    print("Corrected rows:", result["corrected_rows"])
    print("Rejected rows:", result["rejected_rows"])
    print("Recovered amount:", result["recovered_amount"])
    print("Total amount:", sum(result["aggregation"].values()))
import json

from pathlib import Path
from decimal import Decimal

from generator_processing import aggregate_sales as generator
from pandas_processing import aggregate_sales as pandas_method
from duckdb_processing import aggregate_sales as duckdb_method

FILE_PATH = Path("data/sales_2026201117.csv")


def main():

    print("Running Generator...")
    generator_result = generator(FILE_PATH)

    print("Running Pandas...")
    pandas_result = pandas_method(FILE_PATH)

    print("Running DuckDB...")
    duckdb_result = duckdb_method(FILE_PATH)

    assert generator_result == pandas_result, \
        "Generator and Pandas results differ"

    assert generator_result == duckdb_result, \
        "Generator and DuckDB results differ"

    expected_rows = 800_000 + (2026201117 * 7919) % 400_000

    assert generator_result["total_rows"] == expected_rows
    assert generator_result["rejected_rows"] == 0
    assert len(generator_result["aggregation"]) == 24

    total_amount = sum(
        generator_result["aggregation"].values(),
        Decimal("0")
    )

    recovered = generator_result["recovered_amount"]

    report = {
        "status": "PASSED",
        "student_id": "M2026201117",
        "total_rows": generator_result["total_rows"],
        "corrected_rows": generator_result["corrected_rows"],
        "rejected_rows": generator_result["rejected_rows"],
        "recovered_amount": str(recovered),
        "total_amount": str(total_amount),
        "total_without_correction": str(total_amount - recovered),
        "correction_impact_percent": float(
            recovered / total_amount * 100
        ),
        "aggregation_groups": len(generator_result["aggregation"]),
        "aggregation": [
            {
                "category": category,
                "store": store,
                "total_amount": str(amount)
            }
            for (category, store), amount
            in sorted(generator_result["aggregation"].items())
        ]
    }

    with open(
        "results/validation.json",
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(report, f, indent=4, ensure_ascii=False)

    print("\n========== VALIDATION ==========")
    print("Generator vs Pandas: PASSED")
    print("Generator vs DuckDB: PASSED")
    print("Row count: PASSED")
    print("Data quality: PASSED")
    print("Aggregation groups: PASSED")
    print("Total amount:", total_amount)
    print("Recovered amount:", recovered)
    print("All validation checks passed.")


if __name__ == "__main__":
    main()
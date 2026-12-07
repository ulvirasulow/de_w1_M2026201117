import duckdb

from pathlib import Path

FILE_PATH = Path("data/sales_2026201117.csv")


def aggregate_sales(file_path):

    with duckdb.connect() as conn:

        conn.execute("""
            CREATE TEMP VIEW cleaned AS
            SELECT
                category,
                store,
                amount AS raw_amount,
                TRY_CAST(
                    REPLACE(TRIM(amount), ',', '.')
                    AS DECIMAL(18, 2)
                ) AS clean_amount
            FROM read_csv(
                $path,
                header = true,
                all_varchar = true,
                delim = ',',
                quote = '"'
            )
        """.replace(
            "$path",
            "'" + str(file_path).replace("'", "''") + "'"
        ))

        rows = conn.execute("""
            SELECT
                category,
                store,
                SUM(clean_amount)
            FROM cleaned
            WHERE clean_amount IS NOT NULL
            GROUP BY category, store
            ORDER BY category, store
        """).fetchall()

        stats = conn.execute("""
            SELECT
                COUNT(*),
                COUNT(*) FILTER (
                    WHERE raw_amount LIKE '%,%'
                    AND clean_amount IS NOT NULL
                ),
                COUNT(*) FILTER (
                    WHERE clean_amount IS NULL
                ),
                COALESCE(
                    SUM(clean_amount) FILTER (
                        WHERE raw_amount LIKE '%,%'
                    ), 0
                )
            FROM cleaned
        """).fetchone()

    return {
        "aggregation": {
            (category, store): amount
            for category, store, amount in rows
        },
        "total_rows": stats[0],
        "corrected_rows": stats[1],
        "rejected_rows": stats[2],
        "recovered_amount": stats[3]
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
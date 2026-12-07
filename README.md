# Week 1 — Data Engineering Project

## Project Overview

This project focuses on processing large datasets, data cleaning, file format conversion, and performance benchmarking using Python.

## Technologies

- Python
- Pandas
- PyArrow
- DuckDB
- psutil

## Project Features

- Individual dataset generation
- Data profiling and cleaning
- Memory-efficient Python generators
- JSON Lines and Parquet conversion
- Snappy and ZSTD compression
- Pandas chunk-based processing
- DuckDB aggregation
- Execution time and memory benchmarking
- Cross-method result validation

## Project Structure

```text
de-w1-M2026201117/
├── data/
├── src/
├── results/
├── screenshots/
├── gen_w1.py
├── requirements.txt
├── .gitignore
├── REPORT.md
├── DECISIONS.md
└── README.md
```

## Installation

```bash
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
```

## Usage

Generate the dataset:

```bash
mkdir -p data results
python gen_w1.py 2026201117
mv sales_2026201117.csv data/
```

Run data processing and benchmarking:

```bash
python src/inspect_data.py
python src/generator_processing.py
python src/format_conversion.py
python src/benchmark_formats.py
python src/pandas_processing.py
python src/duckdb_processing.py
python src/benchmark_methods.py
python src/validation.py
```

Benchmark and validation results are stored in the `results/` directory. Generated datasets are excluded from Git.

## Author

- **Name:** Ulvi Rasulov
- **Student ID:** M2026201117
- **University:** Azerbaijan Technical University (AzTU)

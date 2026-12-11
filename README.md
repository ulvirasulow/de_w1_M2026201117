# Week 1 — Data Engineering Project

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

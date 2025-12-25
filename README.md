# Financial Data Aggregator & Technical Analysis ETL

A modular Python ETL script that ingests daily stock data, resamples it to a monthly frequency, calculates technical indicators (SMA/EMA), and partitions the output by ticker.

## Project Structure

```
.
├── src/
│   └── monthly_aggregation.py   # Core logic for resampling & calculations
├── output/                      # Generated CSV files (created at runtime)
├── stock_data.csv               # Input dataset (not committed)
├── requirements.txt             # Dependencies
└── README.md                    # Documentation
```

## Quickstart

1) Setup Environment

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

2) Run the ETL Script (uses argparse for flexible paths)

```bash
# Basic usage (assuming input file is in root)
python src/monthly_aggregation.py stock_data.csv --output-dir output
```

## Assumptions & Design Decisions

- Data Cleanliness: Input CSV is well-formed but may be unsorted. The script sorts by date to ensure chronological rolling calculations.
- SMA Initialization: Uses standard rolling mean; the first N-1 rows can be NaN to preserve mathematical correctness.
- EMA Initialization: Uses `adjust=False` (recursive form) to mirror common trading platform behavior; initial EMA uses the SMA seed implicitly via pandas.
- Calendar Logic: Months are calendar-aligned. Open = first trading day of the month; Close = last trading day; High/Low are intra-month max/min; Volume is summed.
- Missing Data: Months missing required OHLC values are dropped to avoid partial aggregates.

## Output Specification

- Generates 10 files (e.g., result_AAPL.csv), each with exactly 24 rows (2-year period).
- Columns: month (month-end timestamp), ticker, open, high, low, close, adjclose, volume, sma_10, sma_20, ema_10, ema_20 (SMA/EMA based on monthly close).

## Verification

- Open/Close: For a given month, the open matches the first daily open and the close matches the last daily close from the source data.
- Row Count: Each generated file contains exactly 24 rows.
- EMA: First EMA value (at index N-1) aligns with the SMA seed; subsequent values follow the recursive weighting.

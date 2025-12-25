from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable

import pandas as pd


EXPECTED_COLUMNS = [
    "date",
    "volume",
    "open",
    "high",
    "low",
    "close",
    "adjclose",
    "ticker",
]


def load_prices(csv_path: Path) -> pd.DataFrame:
    """Read the CSV and ensure required columns exist."""
    df = pd.read_csv(csv_path, parse_dates=["date"])
    missing = set(EXPECTED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing columns: {sorted(missing)}")
    return df[EXPECTED_COLUMNS].copy()


def monthly_ohlc(ticker_df: pd.DataFrame) -> pd.DataFrame:
    """Resample one ticker to month-end OHLCV."""
    ticker_df = ticker_df.sort_values("date").set_index("date")
    monthly = (
        ticker_df.resample("ME").agg(
            open=("open", "first"),
            high=("high", "max"),
            low=("low", "min"),
            close=("close", "last"),
            adjclose=("adjclose", "last"),
            volume=("volume", "sum"),
        )
    )
    monthly = monthly.reset_index().rename(columns={"date": "month"})
    monthly["month"] = monthly["month"].dt.to_period("M").dt.to_timestamp("M")
    return monthly.dropna(subset=["open", "close", "high", "low"])


def add_indicators(monthly_df: pd.DataFrame) -> pd.DataFrame:
    """Compute SMA/EMA on monthly close prices."""
    enriched = monthly_df.copy()
    enriched["sma_10"] = (
        enriched["close"].rolling(window=10,).mean()
    )
    enriched["sma_20"] = (
        enriched["close"].rolling(window=20,).mean()
    )
    enriched["ema_10"] = enriched["close"].ewm(span=10, adjust=False).mean()
    enriched["ema_20"] = enriched["close"].ewm(span=20, adjust=False).mean()
    return enriched


def process_symbol(symbol: str, df: pd.DataFrame, output_dir: Path) -> Path:
    """Compute monthly aggregates and indicators for a single ticker."""
    monthly = monthly_ohlc(df)
    enriched = add_indicators(monthly)
    enriched.insert(1, "ticker", symbol)
    output_path = output_dir / f"result_{symbol}.csv"
    enriched.to_csv(output_path, index=False)
    return output_path


def partition_and_write(df: pd.DataFrame, output_dir: Path) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for symbol, ticker_df in df.groupby("ticker"):
        path = process_symbol(symbol, ticker_df, output_dir)
        paths.append(path)
    return paths


def run(input_csv: Path, output_dir: Path) -> list[Path]:
    df = load_prices(input_csv)
    return partition_and_write(df, output_dir)


def parse_args(args: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Monthly OHLC aggregation per ticker")
    parser.add_argument(
        "input_csv",
        type=Path,
        help="Path to the input CSV with daily prices",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Directory to write result_{SYMBOL}.csv files",
    )
    return parser.parse_args(args=args)


def main() -> None:
    args = parse_args()
    paths = run(args.input_csv, args.output_dir)
    print(f"Wrote {len(paths)} files to {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()

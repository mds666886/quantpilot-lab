from __future__ import annotations

import numpy as np
import pandas as pd


def generate_ohlcv(symbol: str = "BTCUSDT", rows: int = 1200, seed: int = 42, timeframe: str = "15min") -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    regimes = np.resize(np.array(["trend", "range", "high_vol", "low_vol"]), rows)
    rng.shuffle(regimes)
    price = np.zeros(rows)
    price[0] = 42000 if symbol.upper().startswith("BTC") else 2800

    for i in range(1, rows):
        regime = regimes[i]
        drift = 0.00045 if regime == "trend" and i % 180 < 100 else -0.00005
        vol = {"trend": 0.006, "range": 0.003, "high_vol": 0.014, "low_vol": 0.0015}[regime]
        mean_revert = -0.08 * ((price[i - 1] / price[max(0, i - 50)] - 1) if regime == "range" else 0)
        ret = drift + mean_revert + rng.normal(0, vol)
        price[i] = max(10, price[i - 1] * (1 + ret))

    close = price
    open_ = np.r_[price[0], price[:-1]] * (1 + rng.normal(0, 0.001, rows))
    spread = np.abs(rng.normal(0.003, 0.002, rows))
    high = np.maximum(open_, close) * (1 + spread)
    low = np.minimum(open_, close) * (1 - spread)
    base_volume = 1200 if symbol.upper().startswith("BTC") else 8000
    volume = base_volume * (1 + np.abs(np.diff(np.r_[price[0], price])) / close * 35) * rng.lognormal(0, 0.35, rows)
    index = pd.date_range("2025-01-01", periods=rows, freq=timeframe)
    return pd.DataFrame(
        {
            "timestamp": index,
            "open": open_,
            "high": high,
            "low": low,
            "close": close,
            "volume": volume,
            "regime": regimes,
        }
    )


def load_csv(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    required = {"timestamp", "open", "high", "low", "close", "volume"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"CSV 缺少字段: {', '.join(sorted(missing))}")
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df.sort_values("timestamp").reset_index(drop=True)


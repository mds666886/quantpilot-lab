from __future__ import annotations

import numpy as np
import pandas as pd


def ema(series: pd.Series, span: int) -> pd.Series:
    return series.ewm(span=span, adjust=False).mean()


def rsi(close: pd.Series, window: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(window).mean()
    loss = (-delta.clip(upper=0)).rolling(window).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def atr(df: pd.DataFrame, window: int = 14) -> pd.Series:
    prev_close = df["close"].shift(1)
    tr = pd.concat(
        [(df["high"] - df["low"]), (df["high"] - prev_close).abs(), (df["low"] - prev_close).abs()],
        axis=1,
    ).max(axis=1)
    return tr.rolling(window).mean()


def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["ema12"] = ema(out["close"], 12)
    out["ema26"] = ema(out["close"], 26)
    out["macd_line"] = out["ema12"] - out["ema26"]
    out["macd_signal"] = ema(out["macd_line"], 9)
    out["macd_hist"] = out["macd_line"] - out["macd_signal"]
    out["rolling_high_20"] = out["high"].rolling(20).max().shift(1)
    out["volume_sma20"] = out["volume"].rolling(20).mean()
    out["atr14"] = atr(out, 14)
    out["atr50_mean"] = out["atr14"].rolling(50).mean()
    out["rsi14"] = rsi(out["close"], 14)
    out["momentum_12"] = out["close"].pct_change(12)
    out["volatility_24"] = out["close"].pct_change().rolling(24).std()
    out["volume_change"] = out["volume"].pct_change(12)
    out["breakout_strength"] = out["close"] / out["rolling_high_20"] - 1
    out["future_return_6"] = out["close"].pct_change(6).shift(-6)
    return out


def build_signals(df: pd.DataFrame) -> pd.DataFrame:
    out = add_indicators(df)
    out["entry_signal"] = (
        (out["ema12"] > out["ema26"])
        & (out["macd_line"] > out["macd_signal"])
        & (out["close"] > out["rolling_high_20"])
        & (out["volume"] > out["volume_sma20"] * 1.5)
        & (out["atr14"] > out["atr50_mean"])
    )
    out["exit_signal"] = out["close"] < out["ema26"]
    return out.ffill().fillna(0)

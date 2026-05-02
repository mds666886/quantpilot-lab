from __future__ import annotations

import numpy as np
import pandas as pd

from ..models.schemas import FactorAnalysis


FACTOR_COLUMNS = ["momentum_12", "volatility_24", "volume_change", "breakout_strength", "rsi14", "macd_hist", "atr14"]


def _safe_corr(a: pd.Series, b: pd.Series) -> float:
    joined = pd.concat([a, b], axis=1).replace([np.inf, -np.inf], np.nan).dropna()
    if len(joined) < 20:
        return 0.0
    return float(joined.iloc[:, 0].corr(joined.iloc[:, 1]))


def analyze_factors(df: pd.DataFrame) -> FactorAnalysis:
    clean = df.replace([np.inf, -np.inf], np.nan).dropna(subset=["future_return_6"])
    ic = {col: round(_safe_corr(clean[col], clean["future_return_6"]), 4) for col in FACTOR_COLUMNS if col in clean}
    layered: dict[str, list[dict[str, float | str]]] = {}
    for col in ["momentum_12", "breakout_strength", "rsi14"]:
        if col not in clean or clean[col].nunique() < 5:
            continue
        buckets = pd.qcut(clean[col].rank(method="first"), 5, labels=["Q1", "Q2", "Q3", "Q4", "Q5"])
        grouped = clean.assign(bucket=buckets).groupby("bucket", observed=False)["future_return_6"].mean()
        layered[col] = [{"bucket": str(idx), "mean_forward_return": float(val)} for idx, val in grouped.items()]

    corr_matrix = clean[[c for c in FACTOR_COLUMNS if c in clean]].corr().fillna(0)
    correlation = []
    for row in corr_matrix.index:
        item: dict[str, float | str] = {"factor": str(row)}
        item.update({col: float(corr_matrix.loc[row, col]) for col in corr_matrix.columns})
        correlation.append(item)

    notes = [
        "IC 为简化相关性估计，不代表稳定可交易 alpha。",
        "若单个因子分层收益不单调，应优先做 regime 和参数敏感性检查。",
        "因子相关性过高时，组合条件可能只是重复表达同一类趋势暴露。",
    ]
    return FactorAnalysis(ic=ic, layered_returns=layered, correlation=correlation, stability_notes=notes)


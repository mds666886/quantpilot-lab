from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "api"))

from app.data.generator import generate_ohlcv


def main() -> None:
    out_dir = ROOT / "examples" / "sample_data"
    out_dir.mkdir(parents=True, exist_ok=True)
    for symbol in ["BTCUSDT", "ETHUSDT"]:
        df = generate_ohlcv(symbol=symbol, rows=1200)
        df.to_csv(out_dir / f"{symbol.lower()}_15m_sample.csv", index=False)
        print(f"wrote {out_dir / f'{symbol.lower()}_15m_sample.csv'}")


if __name__ == "__main__":
    main()


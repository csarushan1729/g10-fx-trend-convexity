"""Download (once) and cache the public datasets used in the study.

All series come from the github.com/datasets mirrors of public sources:
  FX    - Federal Reserve H.10 noon buying rates (via FRED)
  VIX   - CBOE Volatility Index daily closes
  S&P   - Shiller monthly S&P 500 series
  Brent - EIA Europe Brent spot price, daily
Everything is cut at DATA_END so that results match the paper even after the mirrors update.
"""
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"
FIG = ROOT / "fig"
DATA_END = "2026-12-01"

BASE = "https://raw.githubusercontent.com/datasets"
SOURCES = {
    "fx_daily.csv": f"{BASE}/exchange-rates/main/data/daily.csv",
    "vix.csv":      f"{BASE}/finance-vix/main/data/vix-daily.csv",
    "sp.csv":       f"{BASE}/s-and-p-500/main/data/data.csv",
    "brent.csv":    f"{BASE}/oil-prices/main/data/brent-daily.csv",
}

def path(name: str) -> Path:
    """Return the local path of a dataset, downloading it on first use."""
    DATA.mkdir(exist_ok=True)
    p = DATA / name
    if not p.exists():
        print(f"downloading {name} ...")
        urllib.request.urlretrieve(SOURCES[name], p)
    return p

for d in (RESULTS, FIG):
    d.mkdir(exist_ok=True)

if __name__ == "__main__":
    for name in SOURCES:
        print(name, path(name))

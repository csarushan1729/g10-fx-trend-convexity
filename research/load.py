import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import pandas as pd
from data import path, DATA_END
from load2 import M

def load():
    """1999+ panel used in the first round of exploration (EUR available).
    Rows where every G10 series is missing are dropped (the main study's loader keeps
    them as flat days instead; numbers differ slightly between the two in the 2nd decimal)."""
    fx = pd.read_csv(path('fx_daily.csv'), parse_dates=['Date']).pivot(index='Date', columns='Country', values='Exchange rate')
    px = pd.DataFrame({code: 1.0 / fx[c] for c, code in M.items()})
    px = px.loc['1999-01-04':DATA_END].dropna(how='all').ffill(limit=3)
    vix = pd.read_csv(path('vix.csv'), parse_dates=['DATE']).set_index('DATE')['CLOSE'].loc[:DATA_END]
    return px, vix

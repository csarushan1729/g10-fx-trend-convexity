import pandas as pd, numpy as np
from data import path, DATA_END
M={'Australia':'AUD','Canada':'CAD','Switzerland':'CHF','Euro':'EUR','United Kingdom':'GBP',
   'Japan':'JPY','Norway':'NOK','New Zealand':'NZD','Sweden':'SEK'}
def load():
    fx=pd.read_csv(path('fx_daily.csv'),parse_dates=['Date']).pivot(index='Date',columns='Country',values='Exchange rate')
    px=pd.DataFrame({code:1.0/fx[c] for c,code in M.items()})
    px=px.loc['1971-01-04':DATA_END].ffill(limit=3)
    vix=pd.read_csv(path('vix.csv'),parse_dates=['DATE']).set_index('DATE')['CLOSE'].loc[:DATA_END]
    return px,vix

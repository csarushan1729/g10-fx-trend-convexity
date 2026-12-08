import pandas as pd, numpy as np
M={'Australia':'AUD','Canada':'CAD','Switzerland':'CHF','Euro':'EUR','United Kingdom':'GBP',
   'Japan':'JPY','Norway':'NOK','New Zealand':'NZD','Sweden':'SEK'}
def load():
    fx=pd.read_csv('/home/claude/data/fx_daily.csv',parse_dates=['Date']).pivot(index='Date',columns='Country',values='Exchange rate')
    px=pd.DataFrame({code:1.0/fx[c] for c,code in M.items()})
    px=px.loc['1971-01-04':].ffill(limit=3)
    vix=pd.read_csv('/home/claude/data/vix.csv',parse_dates=['DATE']).set_index('DATE')['CLOSE']
    return px,vix

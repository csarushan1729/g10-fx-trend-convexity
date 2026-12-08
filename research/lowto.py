import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import warnings; warnings.filterwarnings('ignore')
import pandas as pd, numpy as np
from load2 import load
px,vix=load()
m=px.resample('ME').last(); rm=m.pct_change()
IS=slice('1976-01-01','2012-12-31')
def st(p):
    p=p.dropna(); a=p.mean()*12; v=p.std()*np.sqrt(12); return f"ret {a*100:5.2f} vol {v*100:5.2f} SR {a/v:5.2f} t {a/v*np.sqrt(len(p)/12):5.2f} n={len(p)}"
vol=rm.rolling(36,min_periods=24).std()
def xs(sig):
    s=sig.sub(sig.mean(axis=1),axis=0); return s.div(s.abs().sum(axis=1),axis=0)
for L in [1,3,6,12,24,36,60]:
    sig=-np.log(m).diff(L)
    w=xs(sig); p=(w.shift(1)*rm).sum(axis=1).where(w.shift(1).notna().sum(axis=1)>=6)
    print(f"XS reversal L={L:2d}m  ", st(p.loc[IS]))
for L in [1,3,6,12]:
    sig=np.sign(np.log(m).diff(L))
    w=sig/vol; w=w.div(w.notna().sum(axis=1),axis=0)*0.10/np.sqrt(12)
    p=(w.shift(1)*rm).sum(axis=1)
    print(f"TSMOM L={L:2d}m        ", st(p.loc[IS]))
# dollar factor: average foreign ccy vs USD
print("Dollar (long fx basket)", st(rm.mean(axis=1).loc[IS]))

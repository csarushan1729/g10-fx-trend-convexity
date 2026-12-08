import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd, numpy as np
from load import load
px,vix=load(); r=px.pct_change().iloc[1:]
vix=vix.reindex(r.index).ffill()
IS=slice('1999-01-01','2012-12-31')
def stats(p, name):
    p=p.dropna(); ann=p.mean()*252; vol=p.std()*np.sqrt(252)
    print(f"{name:40s} ret {ann*100:6.2f}%  vol {vol*100:5.2f}%  SR {ann/vol:5.2f}")
def xs_rev(k, lag=1):
    s=-(px.pct_change(k)); s=s.sub(s.mean(1),axis=0)
    w=s.div(s.abs().sum(1),axis=0)          # dollar neutral, gross 1
    return w
def run(w, lag=1, cost_bps=0):
    W=w.shift(lag); pnl=(W*r).sum(1)
    to=W.diff().abs().sum(1); return pnl - to*cost_bps/1e4, to
for k in [1,2,3,5,10,21]:
    for lag in [1,2]:
        p,to=run(xs_rev(k),lag); stats(p.loc[IS], f"XS reversal k={k} lag={lag} gross")
# TSMOM
vol=r.ewm(span=60).std()*np.sqrt(252)
for L in [21,63,126,252]:
    w=np.sign(px.pct_change(L))*(0.10/vol)/9
    p,to=run(w,1); stats(p.loc[IS],f"TSMOM L={L} gross")
    s=px.pct_change(L); s=s.sub(s.mean(1),axis=0); w=s.div(s.abs().sum(1),axis=0)
    p,to=run(w,1); stats(p.loc[IS],f"XSMOM L={L} gross")

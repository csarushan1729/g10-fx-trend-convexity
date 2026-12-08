import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import warnings; warnings.filterwarnings('ignore')
import pandas as pd, numpy as np
from load import load
px,vix=load(); r=px.pct_change().iloc[1:]; px=px.loc[r.index]
vix=vix.reindex(r.index).ffill()
IS=slice('1999-01-01','2012-12-31')
def sr(p): p=p.dropna(); return p.mean()*252/(p.std()*np.sqrt(252))
def xs_rev(k):
    s=-(px.pct_change(k)); s=s.sub(s.mean(axis=1),axis=0)
    return s.div(s.abs().sum(axis=1),axis=0)
for k in [3,5,10]:
  for lag in [1,2]:
    W=xs_rev(k).shift(lag); p=(W*r).sum(axis=1)
    v=vix.shift(lag)
    q=pd.qcut(v.loc[IS],3,labels=['low','mid','high'])
    d=p.loc[IS].groupby(q).agg(['mean','std','count'])
    d['ann%']=d['mean']*252*100; d['SR']=d['mean']/d['std']*np.sqrt(252); d['t']=d['mean']/d['std']*np.sqrt(d['count'])
    print(f"k={k} lag={lag}"); print(d[['ann%','SR','t','count']].round(2).to_string())
    # regression of pnl on lagged VIX




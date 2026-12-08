import warnings; warnings.filterwarnings('ignore')
import pandas as pd, numpy as np
from load2 import load
COST_BP={'EUR':0.5,'JPY':0.5,'GBP':0.75,'AUD':0.75,'CAD':0.75,'CHF':1.0,'NZD':1.5,'NOK':2.5,'SEK':2.5}  # one-way, bps of notional
def prep(end):
    px,vix=load(); px=px.loc[:end]
    r=px.pct_change().iloc[1:]; px=px.loc[r.index]
    return px,r,vix.reindex(r.index).ffill()
def trend_signal(px, r, horizons=(21,63,126,252)):
    vol=r.ewm(span=60,min_periods=40).std()
    lp=np.log(px); s=0
    for h in horizons:
        z=lp.diff(h)/(vol*np.sqrt(h))            # vol-normalised h-day move (a t-stat)
        s=s+np.tanh(z/1.0)                       # bounded, smooth: no all-in on extreme z
    return s/len(horizons), vol
def build(px, r, target=0.10, cap=0.35, rebalance='W-WED', horizons=(21,63,126,252), cost_mult=1.0, exec_lag=2, min_assets=5, cost_bp=None):
    sig,vol=trend_signal(px,r,horizons)
    raw=sig.div(vol*np.sqrt(252))                # equal risk per currency
    # portfolio-level scaling with ex-ante EWMA covariance (no look-ahead: uses r up to t)
    cov=r.ewm(span=120,min_periods=60).cov()
    dates=raw.index; W=pd.DataFrame(np.nan,index=dates,columns=raw.columns)
    rb=set(pd.Series(dates,index=dates).resample(rebalance).last().dropna())
    last=None
    for d in dates:
        if d in rb:
            w=raw.loc[d].dropna()
            if len(w)>=min_assets:
                C=cov.loc[d].loc[w.index,w.index].values*252
                pv=np.sqrt(max(w.values@C@w.values,1e-12))
                w=w*(target/pv)
                w=w.clip(-cap*4,cap*4)          # gross notional cap per ccy (4 x 35% = 140% notional)
                last=w.reindex(raw.columns)
        if last is not None: W.loc[d]=last
    W=W.fillna(0)
    Wx=W.shift(exec_lag).fillna(0)               # decide at fix t, trade at fix t+1, earn from t+1 onward
    gross=(Wx*r).sum(axis=1)
    trades=Wx.diff().abs()
    cost=(trades*pd.Series(cost_bp or COST_BP)*cost_mult/1e4).sum(axis=1)
    return dict(vol=trend_signal(px,r,horizons)[1],W=W,Wx=Wx,gross=gross,net=gross-cost,cost=cost,turnover=trades.sum(axis=1),sig=sig)
def stats(p):
    p=p.dropna(); p=p[p.index>=p.ne(0).idxmax()]
    a=p.mean()*252; v=p.std()*np.sqrt(252); eq=(1+p).cumprod(); dd=(eq/eq.cummax()-1)
    from scipy.stats import skew
    m=(1+p).resample('ME').prod()-1
    return dict(ann_ret=a, ann_vol=v, sharpe=a/v, t=a/v*np.sqrt(len(p)/252), max_dd=dd.min(),
                skew_m=skew(m), hit_m=(m>0).mean(), years=len(p)/252)

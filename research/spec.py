import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import warnings; warnings.filterwarnings('ignore')
import pandas as pd, numpy as np
from load import load
px,vix=load(); r=px.pct_change().iloc[1:]; px=px.loc[r.index]
vix=vix.reindex(r.index).ffill()
sig_vol=r.ewm(span=60,min_periods=40).std()
def signal(ks=(3,5,10), skip=1):
    out=0
    for k in ks:
        # k-day return ending `skip` days ago, scaled by asset vol * sqrt(k)
        rk=np.log(px).diff(k).shift(skip)/(sig_vol.shift(skip)*np.sqrt(k))
        z=-(rk.sub(rk.mean(axis=1),axis=0))
        out=out+z
    return out/len(ks)
def weights(sig, halflife=0):
    s=sig.ewm(halflife=halflife).mean() if halflife else sig
    w=s.div(s.abs().sum(axis=1),axis=0)          # gross 1, dollar-neutral
    w=w.div(sig_vol*np.sqrt(252),axis=0)        # inverse-vol per name... then renormalise to target
    return w
def backtest(w, target=0.10, cost_bps=0.0, lag=1):
    raw=(w.shift(lag)*r).sum(axis=1)
    ex=raw.ewm(span=60,min_periods=40).std().shift(1)*np.sqrt(252)
    lev=(target/ex).clip(upper=50)
    W=w.mul(lev,axis=0).shift(lag)
    gross=(W*r).sum(axis=1)
    to=W.diff().abs().sum(axis=1)
    net=gross-to*cost_bps/1e4
    return gross, net, to, W
def st(p):
    p=p.dropna(); a=p.mean()*252; v=p.std()*np.sqrt(252)
    eq=(1+p).cumprod(); dd=(eq/eq.cummax()-1).min()
    return dict(ret=a*100, vol=v*100, SR=a/v, t=a/v*np.sqrt(len(p)/252), maxDD=dd*100)

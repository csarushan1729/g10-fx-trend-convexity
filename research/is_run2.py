import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from engine import *
px,r,vix=prep('2012-12-31')
o=build(px,r); n=o['net']
for a,b in [('1976','1989'),('1990','1999'),('2000','2012')]:
    s=stats(n.loc[a:b]); print(a,b,f"SR {s['sharpe']:.2f} ret {s['ann_ret']*100:.2f} DD {s['max_dd']*100:.1f}")
# per-ccy contribution
contrib=(o['Wx']*r).loc['1976':'2012']
print((contrib.mean()*252*100).round(2).to_dict())
# position-level stop: flatten ccy for 10d if its 10d pnl < -2 sd of pnl
pc=(o['Wx']*r); roll=pc.rolling(10).sum(); sd=pc.rolling(250,min_periods=100).std()*np.sqrt(10)
stop=(roll< -2*sd).shift(1).fillna(False)
blocked=stop.astype(float).rolling(10,min_periods=1).max().astype(bool)
Wx2=o['Wx'].where(~blocked,0); g2=(Wx2*r).sum(axis=1); c2=(Wx2.diff().abs()*pd.Series(COST_BP)/1e4).sum(axis=1)
s=stats((g2-c2).loc['1976':'2012']); print('with stop-loss',f"SR {s['sharpe']:.2f} ret {s['ann_ret']*100:.2f} DD {s['max_dd']*100:.1f}")
# drawdown governor
eq=(1+n).cumprod(); dd=(eq/eq.cummax()-1).shift(1).fillna(0)
sc=(1+dd/0.20).clip(0.5,1)   # cut linearly to 50% at -10% DD
n3=n*sc  # approx (ignores extra cost of scaling)
s=stats(n3.loc['1976':'2012']); print('with DD governor',f"SR {s['sharpe']:.2f} ret {s['ann_ret']*100:.2f} DD {s['max_dd']*100:.1f}")
# VIX regimes and convexity (1990+)
v=vix.shift(2); df=pd.DataFrame({'p':n,'v':v}).loc['1990':'2012'].dropna()
df['q']=pd.qcut(df.v,3,labels=['low','mid','high']); print(df.groupby('q').p.agg(lambda x:x.mean()/x.std()*np.sqrt(252)).round(2).to_dict())
m=(1+n).resample('QE').prod()-1; d=(1+r.mean(axis=1)).resample('QE').prod()-1
X=pd.DataFrame({'m':m,'d':d}).loc['1976':'2012']
import numpy.linalg as la
A=np.c_[np.ones(len(X)),X.d,X.d**2]; b,res,_,_=la.lstsq(A,X.m.values,rcond=None)
e=X.m.values-A@b; s2=e@e/(len(X)-3); se=np.sqrt(np.diag(s2*la.inv(A.T@A)))
print('quarterly smile beta',b.round(3),'t',(b/se).round(2))

# Frozen FX spec applied unchanged to Brent spot (EIA). Writes brent.json.
from engine import *
from data import RESULTS, path, DATA_END
import json, numpy.linalg as la
px=pd.read_csv(path('brent.csv'),parse_dates=['Date']).set_index('Date').loc[:DATA_END,['Price']].rename(columns={'Price':'BRENT'})
r=px.pct_change().iloc[1:]; px=px.loc[r.index]
o=build(px,r,min_assets=1,cost_bp={'BRENT':3.0}); n=o['net']; n=n.loc[n.ne(0).idxmax():]
fx=pd.read_csv(RESULTS/'daily_pnl.csv',index_col=0,parse_dates=True)['net']
P={'full':('1900','2026'),'pre2013':('1900','2012'),'post2013':('2013','2026')}
B={'brent':{k:{kk:float(vv) for kk,vv in stats(n.loc[a:b]).items()} for k,(a,b) in P.items()}}
dq=(1+r['BRENT']).resample('QE').prod()-1; m=(1+n).resample('QE').prod()-1; X=pd.DataFrame({'m':m,'d':dq}).dropna()
for k,(a,b) in P.items():
    x=X.loc[a:b]; A=np.c_[np.ones(len(x)),x.d,x.d**2]; bb=la.lstsq(A,x.m.values,rcond=None)[0]
    e=x.m.values-A@bb; s2=e@e/(len(x)-3); se=np.sqrt(np.diag(s2*la.inv(A.T@A))); B.setdefault('smile',{})[k]={'b':bb.tolist(),'t':(bb/se).tolist(),'n':len(x)}
mm=pd.concat([(1+n).resample('ME').prod()-1,(1+fx).resample('ME').prod()-1],axis=1).dropna()
B['corr_fx']={k:float(mm.loc[a:b].corr().iloc[0,1]) for k,(a,b) in P.items()}
c=pd.concat([n,fx],axis=1).dropna().mean(axis=1)
B['combined']={k:{kk:float(vv) for kk,vv in stats(c.loc[a:b]).items()} for k,(a,b) in P.items()}
B['fx_same_window']={k:{kk:float(vv) for kk,vv in stats(fx.loc[n.index[0]:].loc[a:b]).items()} for k,(a,b) in P.items()}
json.dump(B,open(RESULTS/'brent.json','w'),indent=1)

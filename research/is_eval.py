import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from spec import *
IS=slice('2000-01-01','2012-12-31')
for hl in [0,2,5]:
  for c in [0,0.5,1,2,3]:
    g,n,to,W=backtest(weights(signal(),hl),cost_bps=c)
    s=st(n.loc[IS]); print(f"hl={hl} cost={c}bp  turnover/yr={to.loc[IS].mean()*252:6.1f}x  " + "  ".join(f"{k} {v:6.2f}" for k,v in s.items()))

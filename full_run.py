from engine import *
import json, numpy.linalg as la
from scipy.stats import norm, skew, kurtosis
px,r,vix=prep('2026-12-31')
o=build(px,r); n=o['net']
eq=(1+n).cumprod(); dd=(eq/eq.cummax()-1).shift(1).fillna(0); gov=(1+dd/0.20).clip(0.5,1)
# governor applied to positions (costs recomputed)
Wg=o['Wx'].mul(gov,axis=0); gg=(Wg*r).sum(axis=1); cg=(Wg.diff().abs()*pd.Series(COST_BP)/1e4).sum(axis=1); ng=gg-cg
IS=slice('1976-01-01','2012-12-31'); OOS=slice('2013-01-01','2026-12-31')
R={}
def f(s): return {k:(float(v)) for k,v in s.items()}
for nm,ser in [('net',n),('gross',o['gross']),('net_gov',ng)]:
    R[nm]={'IS':f(stats(ser.loc[IS])),'OOS':f(stats(ser.loc[OOS]))}
R['turnover_OOS']=float(o['turnover'].loc[OOS].mean()*252); R['cost_drag_OOS']=float(o['cost'].loc[OOS].mean()*252)
R['oos_end']=str(r.index[-1].date())
# robustness OOS
rob={}
for nm,kw in [('cost x2',dict(cost_mult=2)),('cost x3',dict(cost_mult=3)),('exec lag 3',dict(exec_lag=3)),('h=21',dict(horizons=(21,))),('h=63',dict(horizons=(63,))),('h=126',dict(horizons=(126,))),('h=252',dict(horizons=(252,))),('monthly rebal',dict(rebalance='ME'))]:
    oo=build(px,r,**kw); rob[nm]={'IS':float(stats(oo['net'].loc[IS])['sharpe']),'OOS':float(stats(oo['net'].loc[OOS])['sharpe'])}
R['robust']=rob
# yearly
yr=((1+n).resample('YE').prod()-1).loc['2013':]; R['yearly_OOS']={str(k.year):float(v) for k,v in yr.items()}
# smile
def smile(sl):
    m=(1+n).resample('QE').prod()-1; d=(1+r.mean(axis=1)).resample('QE').prod()-1
    X=pd.DataFrame({'m':m,'d':d}).loc[sl].dropna()
    A=np.c_[np.ones(len(X)),X.d,X.d**2]; b=la.lstsq(A,X.m.values,rcond=None)[0]
    e=X.m.values-A@b; s2=e@e/(len(X)-3); se=np.sqrt(np.diag(s2*la.inv(A.T@A)))
    return {'b':b.tolist(),'t':(b/se).tolist(),'n':len(X)}
R['smile']={'IS':smile(IS),'OOS':smile(OOS)}
# VIX terciles (cutoffs from IS 1990-2012)
v=vix.shift(2); cuts=v.loc['1990':'2012'].quantile([1/3,2/3]).values
def vt(sl):
    df=pd.DataFrame({'p':n,'v':v}).loc[sl].dropna(); q=pd.cut(df.v,[-1,cuts[0],cuts[1],999],labels=['low','mid','high'])
    return {k:float(g.mean()/g.std()*np.sqrt(252)) for k,g in df.p.groupby(q)}
R['vix_cuts']=cuts.tolist(); R['vix']={'IS':vt(slice('1990','2012')),'OOS':vt(OOS)}
# bootstrap SR CI (stationary block, 21d blocks) OOS
p=n.loc[OOS].values; rng=np.random.default_rng(7); B=2000; L=21; srs=[]
for _ in range(B):
    idx=[]; 
    while len(idx)<len(p):
        s=rng.integers(0,len(p)); idx.extend(range(s,min(s+L,len(p))))
    x=p[np.array(idx[:len(p)])]; srs.append(x.mean()/x.std()*np.sqrt(252))
R['oos_sr_ci']=[float(np.percentile(srs,5)),float(np.percentile(srs,95))]; R['oos_p_sr_le0']=float((np.array(srs)<=0).mean())
# deflated sharpe (Bailey & Lopez de Prado) for IS, N trials ~ 25
def dsr(ser,N,var_sr):
    x=ser.dropna(); T=len(x); sr=x.mean()/x.std(); g3=skew(x); g4=kurtosis(x,fisher=False)
    emax=np.sqrt(var_sr)*((1-0.5772)*norm.ppf(1-1/N)+0.5772*norm.ppf(1-1/(N*np.e)))
    z=(sr-emax)*np.sqrt(T-1)/np.sqrt(1-g3*sr+(g4-1)/4*sr**2); return float(norm.cdf(z)), float(emax*np.sqrt(252))
R['dsr_IS']=dsr(n.loc[IS],25,(0.5/np.sqrt(252))**2)
# correlations
sp=pd.read_csv('/home/claude/data/sp.csv',parse_dates=['Date']).set_index('Date')['SP500'] if False else None
mret=(1+n).resample('ME').prod()-1; dret=(1+r.mean(axis=1)).resample('ME').prod()-1
R['corr_dollar_OOS']=float(pd.concat([mret,dret],axis=1).loc[OOS].corr().iloc[0,1])
# episodes
for nm,a,b in [('GFC','2008-07-01','2009-03-31'),('CHF floor removal','2015-01-14','2015-01-16'),('Covid','2020-02-20','2020-04-30'),('2022 dollar surge','2022-01-01','2022-10-31'),('Brexit vote','2016-06-23','2016-06-27')]:
    R.setdefault('episodes',{})[nm]=float((1+n.loc[a:b]).prod()-1)
json.dump(R,open('results.json','w'),indent=1)
n.to_frame('net').assign(gross=o['gross'],net_gov=ng).to_csv('daily_pnl.csv')
o['Wx'].to_csv('positions.csv')
print(json.dumps(R,indent=1))

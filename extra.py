from engine import *
from data import RESULTS, path, DATA_END
import json
from scipy.stats import norm, skew, kurtosis
px,r,vix=prep('2026-12-31'); R=json.load(open(RESULTS/'results.json'))
n=pd.read_csv(RESULTS/'daily_pnl.csv',index_col=0,parse_dates=True)['net']
# variance ratios by era (monthly log returns, per ccy, then averaged)
m=np.log(px.resample('ME').last()).diff()
def vr(x,q):
    x=x.dropna(); v1=x.var(); vq=x.rolling(q).sum().dropna().var(); return vq/(q*v1)
eras=[('1976','1989'),('1990','1999'),('2000','2012'),('2013','2026')]
R['vr']={f"{a}-{b}":{q:float(np.nanmean([vr(m[c].loc[a:b],q) for c in m])) for q in [3,6,12]} for a,b in eras}
# first-order autocorr monthly
R['ac1']={f"{a}-{b}":float(np.nanmean([m[c].loc[a:b].autocorr() for c in m])) for a,b in eras}
# deflated sharpe with trial variance from configs actually tried
trial_srs=np.array([v['IS'] for v in R['robust'].values()]+[0.95,0.87,0.35,0.24,0.18,0.57,0.56,0.47])  # incl. rejected ideas
N=60
def dsr(ser,N,sd_sr_ann):
    x=ser.dropna(); x=x[x.ne(0).idxmax():]; T=len(x); sr=x.mean()/x.std(); g3=skew(x); g4=kurtosis(x,fisher=False)
    v=(sd_sr_ann/np.sqrt(252))**2
    emax=np.sqrt(v)*((1-0.5772)*norm.ppf(1-1/N)+0.5772*norm.ppf(1-1/(N*np.e)))
    z=(sr-emax)*np.sqrt(T-1)/np.sqrt(1-g3*sr+(g4-1)/4*sr**2); return float(norm.cdf(z)), float(emax*np.sqrt(252))
R['dsr_IS']={'p':dsr(n.loc['1976':'2012'],N,trial_srs.std())[0],'sr0':dsr(n.loc['1976':'2012'],N,trial_srs.std())[1],'N':N,'sd':float(trial_srs.std())}
# S&P monthly tail behaviour
sp=pd.read_csv(path('sp.csv'),parse_dates=['Date']).set_index('Date')['SP500'].loc[:DATA_END]
spr=sp.pct_change(); spr.index=spr.index.to_period('M')
mr=(1+n).resample('ME').prod()-1; mr.index=mr.index.to_period('M')
df=pd.concat([mr.rename('s'),spr.rename('sp')],axis=1).dropna()
out={}
for nm,(a,b) in {'IS':('1976','2012'),'OOS':('2013','2026')}.items():
    d=df.loc[a:b]; w=d[d.sp<=d.sp.quantile(0.1)]
    out[nm]={'corr':float(d.corr().iloc[0,1]),'worst_decile_sp_mean':float(w.sp.mean()),'strat_in_worst_decile':float(w.s.mean()),'strat_all':float(d.s.mean()),'n':len(w)}
R['sp_tail']=out; R['sp_last']=str(df.index[-1])
json.dump(R,open(RESULTS/'results.json','w'),indent=1)
print(json.dumps({k:R[k] for k in ['vr','ac1','dsr_IS','sp_tail','sp_last']},indent=1))

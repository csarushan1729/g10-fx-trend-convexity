from engine import *
from data import RESULTS, FIG
import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'serif','font.size':9,'axes.spines.top':False,'axes.spines.right':False,
 'axes.edgecolor':'#666666','axes.labelcolor':'#191919','xtick.color':'#666666','ytick.color':'#666666',
 'axes.grid':True,'grid.color':'#e6e6e6','grid.linewidth':0.6,'lines.linewidth':1.6})
B,O,G='#257de0','#f47230','#666666'
px,r,vix=prep('2026-12-31'); R=json.load(open(RESULTS/'results.json'))
d=pd.read_csv(RESULTS/'daily_pnl.csv',index_col=0,parse_dates=True); n=d['net']; n=n.loc['1976':]
# Fig 1 equity curve + rolling sharpe
fig,ax=plt.subplots(2,1,figsize=(6.3,4.2),sharex=True,gridspec_kw={'height_ratios':[2.2,1]})
eq=(1+n).cumprod(); ax[0].plot(eq.loc[:'2012'],color=B,label='In-sample (1976–2012)'); ax[0].plot(eq.loc['2013':],color=O,label='Hold-out (2013–Nov 2026)')
ax[0].set_yscale('log'); ax[0].set_ylabel('Growth of 1 (log, net of costs)'); ax[0].legend(frameon=False,loc='upper left')
ax[0].axvline(pd.Timestamp('2013-01-01'),color=G,lw=0.8,ls='--')
rs=n.rolling(756).mean()/n.rolling(756).std()*np.sqrt(252)
ax[1].plot(rs.loc[:'2012'],color=B,lw=1.2); ax[1].plot(rs.loc['2013':],color=O,lw=1.2); ax[1].axhline(0,color=G,lw=0.8)
ax[1].axvline(pd.Timestamp('2013-01-01'),color=G,lw=0.8,ls='--'); ax[1].set_ylabel('3y rolling Sharpe')
fig.tight_layout(); fig.savefig(FIG/'equity.pdf'); fig.savefig(FIG/'equity.png',dpi=160); plt.close()
# Fig 2 smile
m=(1+n).resample('QE').prod()-1; dq=(1+r.mean(axis=1)).resample('QE').prod()-1
X=pd.DataFrame({'m':m,'d':dq}).dropna()
fig,ax=plt.subplots(figsize=(6.3,3.4))
xs=np.linspace(-0.12,0.12,100)
for sl,c,lab in [(slice('1976','2012'),B,'1976–2012'),(slice('2013','2026'),O,'2013–2026')]:
    x=X.loc[sl]; ax.scatter(x.d*100,x.m*100,s=16,color=c,alpha=0.75,edgecolor='white',linewidth=0.6,label=lab)
    k='IS' if c==B else 'OOS'; b=R['smile'][k]['b']; ax.plot(xs*100,(b[0]+b[1]*xs+b[2]*xs**2)*100,color=c,lw=2)
ax.axhline(0,color=G,lw=0.8); ax.axvline(0,color=G,lw=0.8)
ax.set_xlabel('Equal-weight G10 basket vs USD, quarterly return (%)'); ax.set_ylabel('Strategy quarterly return (%)')
ax.legend(frameon=False,loc='upper center'); fig.tight_layout(); fig.savefig(FIG/'smile.pdf'); fig.savefig(FIG/'smile.png',dpi=160); plt.close()
# Fig 3 variance ratios
fig,ax=plt.subplots(figsize=(6.3,2.6)); eras=list(R['vr'].keys()); w=0.25
cols=['#b6d5f8','#519ced','#1757ac']
for i,q in enumerate(['3','6','12']):
    v=[R['vr'][e][q] for e in eras]; ax.bar(np.arange(len(eras))+(i-1)*w,v,w-0.03,color=cols[i],label=f'{q}-month horizon')
ax.axhline(1,color='#191919',lw=0.9); ax.set_xticks(range(len(eras))); ax.set_xticklabels(eras); ax.set_ylim(0.7,1.4)
ax.set_ylabel('Variance ratio'); ax.legend(frameon=False,ncol=3,loc='upper right',fontsize=8); ax.grid(axis='x',visible=False)
fig.tight_layout(); fig.savefig(FIG/'vr.pdf'); fig.savefig(FIG/'vr.png',dpi=160); plt.close()
print('ok')

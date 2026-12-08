from engine import *
from data import RESULTS
import json
px,r,vix=prep('2026-12-31'); o=build(px,r)
W,Wx,vol=o['W'],o['Wx'],o['vol']
IS=slice('1976-01-01','2012-12-31'); OOS=slice('2013-01-01','2026-12-31')
CB=pd.Series(COST_BP)
def pnl_from(Wx_):
    g=(Wx_*r).sum(axis=1); c=(Wx_.diff().abs()*CB/1e4).sum(axis=1); return g-c
def summ(n):
    a,b=stats(n.loc[IS]),stats(n.loc[OOS])
    return {'IS_SR':a['sharpe'],'OOS_SR':b['sharpe'],'IS_DD':a['max_dd'],'OOS_DD':b['max_dd'],'IS_vol':a['ann_vol'],'OOS_vol':b['ann_vol'],'OOS_ret':b['ann_ret']}
R={'base':summ(o['net'])}
# ---- 1. pre-defined trailing exit per position (chandelier, k sigma-months from best price since entry)
def stop_mask(k):
    P=px.values; S=np.sign(W.values); V=vol.values; T,N=P.shape
    mask=np.ones((T,N)); stopped=np.zeros(N,bool); best=np.full(N,np.nan); side=np.zeros(N); nstops=0
    for t in range(T):
        for i in range(N):
            s=S[t,i]
            if s!=side[i]:                      # new trade (or flat->in) resets stop
                side[i]=s; stopped[i]=False; best[i]=P[t,i]
            if s==0 or np.isnan(P[t,i]): continue
            best[i]=max(best[i],P[t,i]) if s>0 else min(best[i],P[t,i])
            if not stopped[i] and np.isfinite(V[t,i]) and s*(P[t,i]/best[i]-1) < -k*V[t,i]*np.sqrt(21):
                stopped[i]=True; nstops+=1
            if stopped[i]: mask[t,i]=0
    m=pd.DataFrame(mask,index=W.index,columns=W.columns).shift(2).fillna(1)   # decided at t, effective after exec lag
    return m,nstops
for k in [2,3]:
    m,ns=stop_mask(k); n=pnl_from(Wx*m); R[f'stop_k{k}']=summ(n)|{'stops_per_year':ns/(len(r)/252)}
    if k==2: mstop=m
# ---- 2. hard halts: daily loss > 2.5% -> flat 5d; drawdown > 20% -> flat 21d, then restart (peak reset)
def halts(Wx_):
    Wv=Wx_.values; rv=r.fillna(0).values; T=len(rv); h=np.ones(T); eq=1; peak=1; until=-1; events=[]
    pend={}
    for t in range(T):
        if t in pend: until=max(until,pend[t]); 
        if t<=until: h[t]=0
        p=h[t]*(Wv[t]@rv[t]); eq*=1+p; peak=max(peak,eq)
        if p<-0.025: pend[t+2]=t+2+4; events.append(('daily',r.index[t]))
        if eq/peak-1<-0.20: pend[t+2]=t+2+20; peak=eq; events.append(('dd',r.index[t]))
    return pd.Series(h,index=r.index),events
h,ev=halts(Wx); n=pnl_from(Wx.mul(h,axis=0)); R['halts']=summ(n)|{'events':[(a,str(b.date())) for a,b in ev]}
eq=(1+o['net']).cumprod(); dd=(eq/eq.cummax()-1).shift(1).fillna(0); gov=(1+dd/0.20).clip(0.5,1)
full=Wx*mstop; h2,ev2=halts(full.mul(gov,axis=0)); nf=pnl_from(full.mul(gov,axis=0).mul(h2,axis=0))
R['full_risk_layer']=summ(nf)|{'events':[(a,str(b.date())) for a,b in ev2]}
# ---- 3. regime filter: efficiency ratio (trending vs choppy) and volatility state
lp=np.log(px); ER=(lp.diff(63).abs()/lp.diff().abs().rolling(63).sum())
cut=np.nanpercentile(ER.loc[IS].values,33.3); R['er_cut']=float(cut)
choppy=(ER<cut)
vpct=vol.rolling(756,min_periods=252).rank(pct=True); volatile=vpct>0.8
# how the base book earned by regime (per-currency pnl attribution)
pc=(Wx*r); reg=pd.DataFrame('trending',index=pc.index,columns=pc.columns)
reg=reg.mask(choppy.shift(2,fill_value=False),'choppy').mask(volatile.shift(2,fill_value=False),'volatile')
att={}
for nm,sl in [('IS',IS),('OOS',OOS)]:
    a=pc.loc[sl].stack(); g=reg.loc[sl].stack().reindex(a.index)
    att[nm]={k:{'ann_pnl_contrib':float(v.sum()/(len(pc.loc[sl])/252)),'share_of_days':float(len(v)/len(a))} for k,v in a.groupby(g)}
R['regime_attrib']=att
for nm,mk in [('stand_aside_choppy',(~choppy).astype(float)),('half_in_volatile',1-0.5*volatile.astype(float))]:
    m=mk.shift(2).fillna(1); x=W.shift(2).fillna(0)*m
    R[nm]=summ(pnl_from(x))
# momentum of momentum: scale by agreement of short vs long signal change
# ---- 4. financing markup on gross notional (CFD/swap style), on top of spot P&L
gross_not=Wx.abs().sum(axis=1); R['avg_gross_notional']={'IS':float(gross_not.loc[IS].mean()),'OOS':float(gross_not.loc[OOS].mean())}
for fee in [0.005,0.01,0.02]:
    R[f'fin_{fee}']=summ(o['net']-gross_not*fee/252)
json.dump(R,open(RESULTS/'overlays.json','w'),indent=1,default=str)
print('overlays done')

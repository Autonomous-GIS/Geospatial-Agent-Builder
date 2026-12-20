import pandas as pd, numpy as np, os, json
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
g=pd.read_csv(D/'conestoga_gauge_daily_2021.csv',parse_dates=['datetime'])[['datetime','discharge_cfs']].rename(columns={'discharge_cfs':'obs'})
s=pd.read_csv(D/'hydrology_daily_simulation.csv',parse_dates=['datetime']).rename(columns={'candidate_simulated_cfs':'sim'})[['datetime','sim']]
x=g.merge(s,on='datetime',how='left',validate='one_to_one').sort_values('datetime')
# Verify candidate vs previous-date observation*1.05
x['prev_obs']=x.obs.shift(1); x['ratio_check']=x.sim/(x.prev_obs*1.05)
x['prev_formula_resid']=x.sim-x.prev_obs*1.05
print('ratio rows',x.ratio_check.notna().sum(),'ratio min/max',x.ratio_check.min(),x.ratio_check.max(),'max abs formula diff',x.prev_formula_resid.abs().max(),'all near exact',np.allclose(x.sim.dropna().values,(x.prev_obs*1.05).dropna().values))
# one-day lag diagnosis: pair observed day t to simulation t+1, using shift simulated one day earlier in series
z=x.copy(); z['sim_lag_corrected']=z.sim.shift(-1); b=z.dropna(subset=['sim_lag_corrected'])
o=b.obs.values; q=b.sim_lag_corrected.values
nse=1-((q-o)**2).sum()/((o-o.mean())**2).sum(); r=np.corrcoef(o,q)[0,1]; pb=100*(q-o).sum()/o.sum();
print('one-day alignment diagnostic n',len(b),'mean obs/sim',o.mean(),q.mean(),'bias_pct',pb,'MAE',np.abs(q-o).mean(),'RMSE',np.sqrt(np.mean((q-o)**2)),'NSE',nse,'r',r,'ratio min/max',np.min(q/o),np.max(q/o))
# contemporaneous residual relation & date of events, largest daily event misalignment
print('sim all days factor prev',float(np.nanmedian(x.ratio_check)))
# Save a plot
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(12,5.6))
ax.plot(x.datetime,x.obs,label='Observed gauge',lw=1.6,color='#1769aa')
ax.plot(x.datetime,x.sim,label='Candidate simulation (same dates)',lw=1.4,color='#d95f02')
ax.set_ylabel('Daily discharge (cfs)'); ax.set_xlabel('Date')
ax.set_title('Observed vs candidate simulated daily discharge')
ax.grid(True,alpha=.25); ax.legend(); fig.tight_layout()
plot=W/'daily_discharge_comparison.png'; fig.savefig(plot,dpi=180); plt.close(fig)
# save diagnostic aligned series and metrics
x.to_csv(W/'daily_discharge_comparison.csv',index=False)
print('artifacts',plot, W/'daily_discharge_comparison.csv')
# print events around large discrepancies
print(x.loc[x.datetime.between('2021-08-16','2021-09-12'),['datetime','obs','sim','prev_obs','prev_formula_resid']].to_string(index=False))

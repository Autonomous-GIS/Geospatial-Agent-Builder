import pandas as pd,numpy as np,os,json
p=os.environ['AGENT_DATA_DIR']; obs=pd.read_csv(os.path.join(p,'conestoga_gauge_daily_2021.csv')); sim=pd.read_csv(os.path.join(p,'hydrology_daily_simulation.csv'))
o=obs.set_index('datetime').discharge_cfs.astype(float); s=sim.set_index('datetime').candidate_simulated_cfs.dropna()
# explicitly aligned one-day-forward relation sim(t) vs obs(t-1)
a=o.reindex(pd.to_datetime(s.index)-pd.Timedelta(days=1)).to_numpy(); b=s.to_numpy();
r=np.corrcoef(a,b)[0,1]; nse=1-np.sum((b-a)**2)/np.sum((a-a.mean())**2); rmse=np.sqrt(np.mean((b-a)**2)); mae=np.mean(np.abs(b-a)); pb=100*(b.sum()-a.sum())/a.sum()
alpha=b.std(ddof=1)/a.std(ddof=1); beta=b.mean()/a.mean(); kge=1-np.sqrt((r-1)**2+(alpha-1)**2+(beta-1)**2)
print({'n':len(b),'shifted_r':r,'shifted_NSE':nse,'shifted_RMSE_cfs':rmse,'shifted_MAE_cfs':mae,'shifted_PBIAS_pct':pb,'shifted_KGE':kge,'ratio_unique':np.unique(np.round(b/a,8)).tolist(),'max_abs_deviation_from_1.05':float(np.max(np.abs(b-1.05*a)))})
print('obs peak date/value',o.idxmax(),o.max(),'sim peak date/value',s.idxmax(),s.max())

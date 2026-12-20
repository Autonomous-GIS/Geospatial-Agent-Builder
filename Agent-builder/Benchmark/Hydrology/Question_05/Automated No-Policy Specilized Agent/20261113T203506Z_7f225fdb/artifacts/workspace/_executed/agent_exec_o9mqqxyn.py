import pandas as pd,numpy as np,os
p=os.environ['AGENT_DATA_DIR']; obs=pd.read_csv(os.path.join(p,'conestoga_gauge_daily_2021.csv')); sim=pd.read_csv(os.path.join(p,'hydrology_daily_simulation.csv'))
obs['datetime']=pd.to_datetime(obs.datetime); sim['datetime']=pd.to_datetime(sim.datetime)
o=obs.set_index('datetime').discharge_cfs.astype(float); s=sim.set_index('datetime').candidate_simulated_cfs.dropna(); a=o.reindex(s.index-pd.Timedelta(days=1)).to_numpy(); b=s.to_numpy()
r=np.corrcoef(a,b)[0,1]; nse=1-((b-a)**2).sum()/((a-a.mean())**2).sum(); rmse=np.sqrt(np.mean((b-a)**2)); mae=np.mean(np.abs(b-a)); pb=100*(b.sum()-a.sum())/a.sum(); alpha=b.std(ddof=1)/a.std(ddof=1); beta=b.mean()/a.mean(); kge=1-np.sqrt((r-1)**2+(alpha-1)**2+(beta-1)**2)
print({'n':len(b),'r':r,'NSE':nse,'RMSE':rmse,'MAE':mae,'PBIAS':pb,'KGE':kge,'ratio':np.unique(np.round(b/a,8)).tolist(),'max_deviation_from_1.05':np.max(np.abs(b-1.05*a))})
print('peaks',obs.iloc[obs.discharge_cfs.argmax()][['datetime','discharge_cfs']].to_dict(),sim.iloc[sim.candidate_simulated_cfs.argmax()][['datetime','candidate_simulated_cfs']].to_dict())
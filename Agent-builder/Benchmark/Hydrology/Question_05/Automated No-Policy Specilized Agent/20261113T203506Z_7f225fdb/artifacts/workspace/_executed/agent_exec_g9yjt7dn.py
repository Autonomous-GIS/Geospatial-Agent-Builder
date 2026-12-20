import os,json,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
o0=pd.read_csv(os.path.join(D,'conestoga_gauge_daily_2021.csv')); s0=pd.read_csv(os.path.join(D,'hydrology_daily_simulation.csv'))
o0['datetime']=pd.to_datetime(o0['datetime']); s0['datetime']=pd.to_datetime(s0['datetime'])
assert o0.datetime.is_unique and s0.datetime.is_unique
assert o0.datetime.min()==pd.Timestamp('2021-08-01') and o0.datetime.max()==pd.Timestamp('2021-11-30')
assert len(o0)==122 and len(s0)==122
m=o0[['datetime','discharge_cfs']].merge(s0[['datetime','candidate_simulated_cfs']],on='datetime',validate='one_to_one').dropna()
o=m.discharge_cfs.to_numpy(float); s=m.candidate_simulated_cfs.to_numpy(float)
r=np.corrcoef(o,s)[0,1]; nse=1-((s-o)**2).sum()/((o-o.mean())**2).sum(); rmse=np.sqrt(np.mean((s-o)**2)); mae=np.mean(abs(s-o)); pb=100*(s.sum()-o.sum())/o.sum(); alpha=s.std(ddof=1)/o.std(ddof=1); beta=s.mean()/o.mean(); kge=1-np.sqrt((r-1)**2+(alpha-1)**2+(beta-1)**2)
prev=o0.set_index('datetime').discharge_cfs.astype(float).reindex(m.datetime-pd.Timedelta(days=1)).to_numpy(); sim=s
print(json.dumps({'n_dates':len(o0),'n_sim_missing':int(s0.candidate_simulated_cfs.isna().sum()),'date_pairs':len(m),'date_metrics':{'r':r,'NSE':nse,'KGE':kge,'RMSE_cfs':rmse,'MAE_cfs':mae,'bias_pct':pb},'lag_relationship_all_equal_1_05_prev':bool(np.allclose(sim,1.05*prev,rtol=0,atol=1e-10)),'peak_obs':o0.loc[o0.discharge_cfs.idxmax(),['datetime','discharge_cfs']].astype(str).to_dict(),'peak_sim':s0.loc[s0.candidate_simulated_cfs.idxmax(),['datetime','candidate_simulated_cfs']].astype(str).to_dict(),'obs_codes':o0['119618_00060_00003_cd'].value_counts().to_dict()},indent=2))
state=json.load(open(os.path.join(W,'skill_task_state.json')))
print('state_exists',state['objective'][:40], 'artifact')
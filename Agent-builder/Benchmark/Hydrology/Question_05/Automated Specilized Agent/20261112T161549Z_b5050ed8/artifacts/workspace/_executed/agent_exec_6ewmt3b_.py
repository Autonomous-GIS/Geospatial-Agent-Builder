from pathlib import Path
import os, json, pandas as pd, numpy as np
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
g=pd.read_csv(D/'conestoga_gauge_daily_2021.csv',parse_dates=['datetime'])
s=pd.read_csv(D/'hydrology_daily_simulation.csv',parse_dates=['datetime'])
# Recompute decisive metrics directly and verify artifact consistency.
x=g[['datetime','discharge_cfs']].merge(s[['datetime','candidate_simulated_cfs']],on='datetime',how='left',validate='one_to_one').sort_values('datetime')
x=x.dropna(subset=['candidate_simulated_cfs'])
o=x.discharge_cfs.to_numpy(float); q=x.candidate_simulated_cfs.to_numpy(float)
err=q-o
lagdiff=(q[1:] - 1.05*o[:-1])
result={'gauge_records':len(g),'gauge_dates_unique':int(g.datetime.nunique()),'gauge_date_min':str(g.datetime.min().date()),'gauge_date_max':str(g.datetime.max().date()),'gauge_missing_discharge':int(g.discharge_cfs.isna().sum()),'qualifier_counts':g['119618_00060_00003_cd'].value_counts().to_dict(),'sim_records':len(s),'sim_missing':int(s.candidate_simulated_cfs.isna().sum()),'paired':len(x),'nse':float(1-(err**2).sum()/((o-o.mean())**2).sum()),'mae':float(np.abs(err).mean()),'rmse':float(np.sqrt((err**2).mean())),'bias_pct':float(100*err.sum()/o.sum()),'obs_peak':{'date':str(x.loc[x.discharge_cfs.idxmax(),'datetime'].date()),'cfs':float(o.max())},'sim_peak':{'date':str(x.loc[x.candidate_simulated_cfs.idxmax(),'datetime'].date()),'cfs':float(q.max())},'max_abs_error':float(np.abs(err).max()),'lag_relation_max_abs_error':float(np.abs(lagdiff).max()),'obs_on_sep2':float(g.loc[g.datetime.eq('2021-09-02'),'discharge_cfs'].iloc[0]),'sim_on_sep2':float(s.loc[s.datetime.eq('2021-09-02'),'candidate_simulated_cfs'].iloc[0]),'png_exists':(W/'daily_discharge_comparison.png').is_file(),'png_bytes':(W/'daily_discharge_comparison.png').stat().st_size,'csv_exists':(W/'daily_discharge_comparison.csv').is_file(),'state_exists':(W/'skill_task_state.json').is_file()}
# Verify CSV is same-day join with expected values and only first-day sim missing.
out=pd.read_csv(W/'daily_discharge_comparison.csv',parse_dates=['datetime'])
result['comparison_csv_rows']=len(out)
result['comparison_csv_date_range']=[str(out.datetime.min().date()),str(out.datetime.max().date())]
result['comparison_csv_matches_gauge_obs']=bool(np.allclose(out.obs,g.sort_values('datetime').discharge_cfs))
result['comparison_csv_sim_missing_dates']=out.loc[out.sim.isna(),'datetime'].dt.strftime('%Y-%m-%d').tolist()
print(json.dumps(result,indent=2))
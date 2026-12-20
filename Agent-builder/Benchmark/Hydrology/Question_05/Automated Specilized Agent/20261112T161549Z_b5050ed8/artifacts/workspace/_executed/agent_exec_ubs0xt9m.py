import pandas as pd, numpy as np, json, os
from pathlib import Path
from scipy.stats import pearsonr, spearmanr
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
g=pd.read_csv(D/'conestoga_gauge_daily_2021.csv',parse_dates=['datetime'])[['datetime','discharge_cfs']]
s=pd.read_csv(D/'hydrology_daily_simulation.csv',parse_dates=['datetime'])
d=s.merge(g,on='datetime',validate='one_to_one').sort_values('datetime')
d['sim']=d.candidate_simulated_cfs; d['obs']=d.discharge_cfs
d['err']=d.sim-d.obs
a=d.dropna(subset=['sim']).copy(); o=a.obs.values; q=a.sim.values
nse=1-np.sum((q-o)**2)/np.sum((o-o.mean())**2)
r=np.corrcoef(o,q)[0,1]
alpha=q.std(ddof=1)/o.std(ddof=1); beta=q.mean()/o.mean(); kge=1-np.sqrt((r-1)**2+(alpha-1)**2+(beta-1)**2)
pbias=100*(q-o).sum()/o.sum()
metrics={
'n_valid':len(a),'n_missing_sim':int(d.sim.isna().sum()),'obs_mean':o.mean(),'sim_mean':q.mean(),'mean_bias':(q-o).mean(),'pbias_sim_minus_obs_pct':pbias,
'MAE':np.mean(np.abs(q-o)),'RMSE':np.sqrt(np.mean((q-o)**2)),'NRMSE_obs_mean_pct':np.sqrt(np.mean((q-o)**2))/o.mean()*100,'NSE':nse,'pearson_r':r,'R2':r**2,'KGE2009':kge,'std_ratio_sim_obs':alpha,'mean_ratio_sim_obs':beta,
'obs_min':o.min(),'sim_min':q.min(),'obs_max':o.max(),'sim_max':q.max(),'obs_max_date':str(a.loc[a.obs.idxmax(),'datetime'].date()),'sim_max_date':str(a.loc[a.sim.idxmax(),'datetime'].date()),
'obs_volume_proxy_cfs_days':o.sum(),'sim_volume_proxy_cfs_days':q.sum(),'sumerr_pct':pbias,
'abs_error_median':np.median(np.abs(q-o)),'abs_error_p90':np.quantile(np.abs(q-o),.9),'abs_error_max':np.max(np.abs(q-o)),
'error_percent_abs_mean':np.mean(np.abs(q-o)/o)*100,'error_ratio_median_pct':np.median((q-o)/o)*100
}
print(json.dumps(metrics,indent=2))
print('\nmonthly')
a['month']=a.datetime.dt.strftime('%Y-%m')
for k, grp in a.groupby('month'):
 oo=grp.obs.values; qq=grp.sim.values
 print(k,'n',len(grp),'mean obs/sim',oo.mean(),qq.mean(),'bias pct',100*(qq-oo).sum()/oo.sum(),'NSE',1-((qq-oo)**2).sum()/((oo-oo.mean())**2).sum(),'MAE',abs(qq-oo).mean(),'obs_peak',grp.loc[grp.obs.idxmax(),['datetime','obs']].to_dict(),'sim_peak',grp.loc[grp.sim.idxmax(),['datetime','sim']].to_dict())
print('\nworst abs error')
print(a.assign(abs_err=lambda x: x.err.abs()).nlargest(10,'abs_err')[['datetime','obs','sim','err']].to_string(index=False))
print('\nflow quantile stats')
for p in [.05,.1,.5,.9,.95]: print(p,np.quantile(o,p),np.quantile(q,p))
# wet/high flow thresholds based on observed distribution; key metrics
for p in [.75,.9,.95]:
 t=np.quantile(o,p); ix=o>=t
 print('obs >=',p,'quantile',t,'n',ix.sum(),'mean obs/sim',o[ix].mean(),q[ix].mean(),'high flow bias pct',100*(q[ix]-o[ix]).sum()/o[ix].sum(),'high flow MAE',abs(q[ix]-o[ix]).mean())
# create factual record
state={'objective':'Assess whether the supplied illustrative daily-flow simulation reproduces observed daily discharge at the gauge for a screening assessment.',
'definitions':{'target':'paired daily discharge at the supplied gauge','observed_support':'2021-08-01 through 2021-11-30, daily','simulated_support':'same dates; one missing simulated value on 2021-08-01','units':'cfs (from supplied field name; both series compared on matched dates)','screening_interpretation':'diagnostic reproduction, not calibration/validation of general model transferability'},
'selected_method':'One-to-one date join to the supplied USGS-labelled daily gauge CSV; compare observed and candidate simulation on available paired days; compute volume/bias, error, efficiency, correlation, flow variability, peaks, and month/high-flow diagnostics.',
'required_inputs':[{'file':'conestoga_gauge_daily_2021.csv','path':str(D/'conestoga_gauge_daily_2021.csv'),'n':len(g),'date_range':'2021-08-01 to 2021-11-30','units':'cfs inferred from discharge_cfs and USGS 00060 label; source metadata not included','provenance':'supplied file; USGS-labelled, site_no 1576500, qualifier A on all 122 values'}, {'file':'hydrology_daily_simulation.csv','path':str(D/'hydrology_daily_simulation.csv'),'n':len(s),'date_range':'2021-08-01 to 2021-11-30','units':'cfs inferred from column labels; metadata not included','provenance':'supplied illustrative candidate series'}],
'verified_evidence':{'one_to_one dates':True,'all gauge days present':True,'observations match supplied gauge':True,'paired_days':len(a),'simulation_missing_days':int(d.sim.isna().sum()),'metrics':metrics},
'completed_operations':['Read both CSVs','checked date uniqueness/continuity and missingness','joined by date and verified observations match','computed performance and diagnostic metrics'],
'unresolved_assumptions':['Daily-value timestamp/aggregation convention not documented','simulation generation, calibration status, scenario, model structure, and parameter provenance not supplied','site number formatting and gauge identity should be confirmed from authoritative metadata; site_no in file appears without the leading zero expected in common USGS site-number format','four-month sample does not establish year-round or out-of-period performance'],
'validation_gates':['Check one-to-one dates and missing values','Check unit compatibility','Quantify bias/error/variability/peaks and diagnostics','Avoid universal pass threshold; interpret for stated screening purpose','State limits of short record and no independent validation'],
'next_action':'Summarize screening suitability and provide computed results with caveats.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('\nState saved',W/'skill_task_state.json')
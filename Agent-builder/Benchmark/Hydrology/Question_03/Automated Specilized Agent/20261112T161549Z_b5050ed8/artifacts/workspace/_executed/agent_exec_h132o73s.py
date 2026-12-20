import os, json, pandas as pd, numpy as np, matplotlib.pyplot as plt
w=os.environ['AGENT_WORKSPACE']; base=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(base+'/conestoga_gauge_daily_2021.csv',parse_dates=['date']); q='discharge_cfs'
# Summary table
stats={
 'period_start':d.date.min().date().isoformat(),'period_end':d.date.max().date().isoformat(),'n_daily_values':len(d),
 'mean_cfs':d[q].mean(),'median_cfs':d[q].median(),'min_cfs':d[q].min(),'max_cfs':d[q].max(),
 'p90_cfs':d[q].quantile(.90),'p95_cfs':d[q].quantile(.95),'days_over_1000_cfs':int((d[q]>1000).sum()),
 'days_over_2000_cfs':int((d[q]>2000).sum()),'days_over_5000_cfs':int((d[q]>5000).sum()),
 'september_fraction_total_daily_flow':d.loc[d.date.dt.month.eq(9),q].sum()/d[q].sum(),
 'max_cms':d[q].max()*0.028316846592,'mean_cms':d[q].mean()*0.028316846592}
pd.DataFrame([stats]).to_csv(os.path.join(w,'conestoga_screening_summary.csv'),index=False)
fig,ax=plt.subplots(figsize=(11,4.5)); ax.plot(d.date,d[q],color='#21618c',lw=1.6); ax.fill_between(d.date,d[q],0,color='#85c1e9',alpha=.28); ax.scatter(d.loc[d[q].idxmax(),'date'],d[q].max(),color='#c0392b',zorder=3); ax.annotate('Sep 2: 13,800 cfs', (d.loc[d[q].idxmax(),'date'],d[q].max()),xytext=(12,-8),textcoords='offset points',ha='left',va='top',fontsize=9,color='#922b21'); ax.set(title='Conestoga River gauge — supplied daily mean discharge, 2021',ylabel='Daily mean discharge (ft³/s)',xlabel='Date'); ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(os.path.join(w,'conestoga_screening_hydrograph.png'),dpi=180); plt.close(fig)
state_path=os.path.join(w,'skill_task_state.json'); state=json.load(open(state_path));
state['verified_evidence']=[
 {'artifact':'data/conestoga_gauge_daily_2021.csv','finding':'122 daily values on every consecutive date 2021-08-01 through 2021-11-30; all supplied qualifier codes A; discharge_cfs min 118, median 382.5, mean 631.7, max 13,800; largest value 2021-09-02.'},
 {'artifact':'data/conestoga_outlet.gpkg','finding':'one point at (-76.27718, 40.05010), EPSG:4326.'},
 {'artifact':'data/H02_regional.gpkg','finding':'EPSG:4326; 4 HUC8 polygons and 47 HUC12 polygons; point intersects HUC8 02050306 (Lower Susquehanna; 6,439.24 km2) and HUC12 020503061107 (Lower Conestoga River; 142.66 km2). HUC12 tohuc field for 061107 is 020503061706.'},
 {'artifact':'data/H01_lancaster_dem.tif','finding':'EPSG:26918, approximately 10 m grid; supplied extent includes outlet. No conditioned/routed/independently validated catchment was produced.'},
 {'artifact':'Workspace/conestoga_screening_summary.csv','finding':'computed screening statistics for supplied record.'},
 {'artifact':'Workspace/conestoga_screening_hydrograph.png','finding':'plot of supplied daily mean discharge.'}
]
state['completed_operations'] += ['Validated uninterrupted daily dates and supplied qualifier codes; calculated descriptive/high-flow statistics and episode peaks.','Checked HUC layer level counts, CRS, attributes, areas and outlet overlay; confirmed outlet falls in one HUC8 and one HUC12.','Inspected DEM CRS, resolution, extent; intentionally did not assert a catchment without conditioning/routing and independent checks.','Saved summary CSV and hydrograph PNG.']
state['unresolved_assumptions']=['Daily qualifier A is reported as supplied; no separate source metadata file was provided to interpret qualifier semantics independently.','Discharge-only data do not identify rainfall/event cause, instantaneous flood crest, or effects of regulation/withdrawals.','Hydrologic unit polygons and their flow-to links are not a gauge-specific upstream-area crosswalk; station position along routed channel within HUC12 is not established.','One four-month period cannot characterize annual or long-term hydrologic regime or flood recurrence.']
state['validation_gates']=['Date continuity, units, and supplied quality-code consistency verified.','Spatial CRS, feature scale, gauge overlay, areas, and HUC topology attributes inspected; no unsupported basin attribution.','Flow statistic and event statements derived from source observations; daily means distinguished from instantaneous peaks.','Long-term/frequency, rainfall attribution, and gauge-specific HUC contribution remain explicitly limited.']
state['next_action']='Deliver screening interpretation and limitations with period, gauge-to-HUC overlay, and generated artifacts.'
json.dump(state,open(state_path,'w'),indent=2)
print(json.dumps(stats,indent=2)); print('artifacts',os.path.join(w,'conestoga_screening_summary.csv'),os.path.join(w,'conestoga_screening_hydrograph.png'))
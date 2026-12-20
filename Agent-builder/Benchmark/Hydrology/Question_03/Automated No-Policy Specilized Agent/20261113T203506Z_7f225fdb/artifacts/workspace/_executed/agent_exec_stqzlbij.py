from pathlib import Path
import os,json
import pandas as pd, numpy as np, geopandas as gpd
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
p=D/'conestoga_gauge_daily_2021.csv'; df=pd.read_csv(p,parse_dates=['datetime'])
print('rows',len(df),'unique dates',df.datetime.nunique(),'duplicates',int(df.datetime.duplicated().sum()),'range',df.datetime.min(),df.datetime.max(),'consecutive',(df.datetime.diff().dropna()==pd.Timedelta(days=1)).all())
print('site/agency',df.site_no.unique(),df.agency_cd.unique(),'units header',df.columns.tolist(),'all qualifier',df['119618_00060_00003_cd'].value_counts().to_dict(),'csv equality',bool((df.discharge_cfs==df['119618_00060_00003']).all()))
q=df.discharge_cfs
print('stats',q.min(),q.median(),q.mean(),q.quantile(.9),q.quantile(.95),q.max(),df.loc[q.idxmax(),'datetime'].date(),'over1000',int((q>1000).sum()),'over500',int((q>500).sum()))
print('event key values',df[df.datetime.isin(pd.to_datetime(['2021-08-19','2021-09-01','2021-09-02','2021-09-03','2021-09-09','2021-09-23','2021-10-30']))][['datetime','discharge_cfs']].to_string(index=False))
print('HUC attributes')
g=gpd.read_file(D/'H02_regional.gpkg'); pt=gpd.read_file(D/'conestoga_outlet.gpkg').geometry.iloc[0]
for name in ['Lower Conestoga River','Lower Susquehanna']:
 r=g[g.name==name].iloc[0]; print(name,r.get('huc12'),r.get('huc8'),r.areasqkm,'intersects',r.geometry.intersects(pt))
print('artifact exists', (W/'conestoga_daily_discharge_2021.png').exists(), (W/'skill_task_state.json').exists())
print('area mi2',142.66/2.58999,6439.24/2.58999,'area ratio',6439.24/142.66)

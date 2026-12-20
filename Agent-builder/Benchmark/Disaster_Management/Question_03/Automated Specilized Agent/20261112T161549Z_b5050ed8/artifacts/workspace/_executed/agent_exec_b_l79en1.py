import os,json,pandas as pd, geopandas as gpd,numpy as np
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']);D=Path(os.environ['AGENT_DATA_DIR'])
# inventory and package re-open checks
for name in ['ida_2021_lancaster_incident_map.png','ida_2021_lancaster_incident_map.pdf','ida_2021_lancaster_situation_report.pdf','ida_2021_lancaster_situation_report.md','tract_exposure_screening.csv','ida_2021_lancaster_gauge_window.png','skill_task_state.json']:
 p=W/name;print(name,p.exists(),p.stat().st_size if p.exists() else None)
# recalculations
foot=gpd.read_file(D/'ida_2021_lancaster_footprint.gpkg'); tr=gpd.read_file(D/'lancaster_2020_population_tracts.gpkg'); sc=gpd.read_file(D/'schools_lancaster_2021.gpkg')
print('source',{'foot_features':len(foot),'foot_crs':str(foot.crs),'foot_valid':bool(foot.geometry.is_valid.all()),'gridcode':foot.gridcode.unique().tolist(),'tracts':len(tr),'tract_crs':str(tr.crs),'tract_valid':bool(tr.geometry.is_valid.all()),'schools':len(sc),'schoolyear':sc.SCHOOLYEAR.unique().tolist()})
fp=foot.to_crs(26918); tp=tr.to_crs(26918); sp=sc.to_crs(26918); u=fp.geometry.union_all()
calc=tp.geometry.intersection(u).area/tp.area*pd.to_numeric(tp.P1_001N)
hit=sp.geometry.intersects(u); near=sp.geometry.distance(u).min()
print('recomputed',{'union_area_km2':u.area/1e6,'intersecting_tracts':int((tp.geometry.intersection(u).area>0).sum()),'pop_alloc':calc.sum(),'school_hits':int(hit.sum()),'nearest_m':near,'tract_overlap_max_area':max([tp.geometry.iloc[i].intersection(tp.geometry.iloc[j]).area for i in range(len(tp)) for j in range(i+1,len(tp))]),'uncovered_foot_area':u.difference(tp.geometry.union_all()).area})
calc_csv=pd.read_csv(W/'tract_exposure_screening.csv');print('csv rows/sum',len(calc_csv),calc_csv.estimated_pop.sum(),calc_csv.GEOID.is_unique)
q=pd.read_csv(D/'conestoga_gauge_daily_2021.csv',parse_dates=['date']);print('gauge max',q.loc[q.discharge_cfs.idxmax(),['date','discharge_cfs']].to_dict(),'records',len(q),'missing_dates',len(pd.date_range(q.date.min(),q.date.max()).difference(q.date)))
# PDF text/page audit
try:
 import fitz
 for name in ['ida_2021_lancaster_situation_report.pdf','ida_2021_lancaster_incident_map.pdf']:
  doc=fitz.open(W/name);print(name,'pages',len(doc),'textchars',sum(len(p.get_text()) for p in doc))
  if name.endswith('situation_report.pdf'):
   for i,p in enumerate(doc):print('page',i+1,'chars',len(p.get_text()),'has caveat',any(s in p.get_text().lower() for s in ['undocumented','uniform']))
except Exception as e: print('pdf audit error',str(e))
import os, json, pandas as pd, geopandas as gpd, numpy as np
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
e=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg')); s=gpd.read_file(os.path.join(D,'pm25_screen_grid.gpkg'))
c=pd.read_csv(os.path.join(D,'epa_pm25_2024_panjny_candidate_rows.csv'))
near=pd.read_csv(os.path.join(W,'pm25_screen_location_nearest_monitor.csv'))
print('monitor shape/CRS, unique IDs/geomvalid:',e.shape,e.crs,e.site_id.nunique(),e.geometry.is_valid.all(),e.geometry.geom_type.value_counts().to_dict())
print('monitor coords match attrs:',np.max(np.abs(e.geometry.x-e.longitude)),np.max(np.abs(e.geometry.y-e.latitude)))
print('screen shape/CRS, unique IDs/geomvalid:',s.shape,s.crs,s.location_id.nunique(),s.geometry.is_valid.all(),s.geometry.geom_type.value_counts().to_dict())
print('screen attrs:',s.columns.tolist(),'nearest artifact rows, unique ids:',near.shape,near.location_id.nunique())
print('nearest distances summary:',near.nearest_distance_km_spherical.describe(percentiles=[.1,.25,.5,.75,.9]).round(2).to_dict(), 'counts >25/50/75:',[(near.nearest_distance_km_spherical>x).sum() for x in (25,50,75)])
print('artifact foreign key matching:',set(near.location_id)==set(s.location_id),set(near.nearest_site_id)<=set(e.site_id))
print('candidate rows:',c.shape,'unique site keys',c.site_key.nunique(),'years',c.Year.value_counts().to_dict(),'unit values',c['Units of Measure'].value_counts().to_dict())
# exact match each site layer value to one or more candidate rows
c['site_key']=c.site_key.astype(str); results=[]
for _,m in e.iterrows():
 x=c[(c.site_key==m.site_id)&np.isclose(c['Arithmetic Mean'],m.pm25_ug_m3,rtol=0,atol=1e-8)]
 results.append((m.site_id,len(x),sorted(x['Sample Duration'].dropna().unique()),sorted(x['Metric Used'].dropna().unique()),sorted(x['Pollutant Standard'].dropna().unique()),sorted(x['Completeness Indicator'].dropna().unique())))
print('site exact match count',sum(len(x[1:])>0 for x in results),'exact duration assignment counts',pd.Series([x[2][0] if len(x[2])==1 else 'MULTI' for x in results]).value_counts().to_dict())
print('all 87 duration one each',all(len(x[2])==1 for x in results),'metric counts',pd.Series([x[3][0] if len(x[3])==1 else 'MULTI' for x in results]).value_counts().to_dict())
print('quality states in exact records',pd.Series([','.join(x[5]) for x in results]).value_counts().to_dict())
print('candidate source examples by duration')
for d in ['1 HOUR','24 HOUR','24-HR BLK AVG']:
 x=c[c['Sample Duration']==d]
 print(d,'N',len(x),'metrics',x['Metric Used'].value_counts().to_dict(),'standards',x['Pollutant Standard'].nunique(),'units',x['Units of Measure'].unique().tolist())
# layer summary state counts/stats
st=e.site_id.str[:2].map({'34':'NJ','36':'NY','42':'PA'})
print(e.assign(state=st).groupby('state').pm25_ug_m3.agg(['count','mean','median','min','max']).round(3).to_dict('index'))
# recorded run artifacts exist
print('state file?',os.path.exists(os.path.join(W,'skill_task_state.json')),'nearest file?',os.path.exists(os.path.join(W,'pm25_screen_location_nearest_monitor.csv')))

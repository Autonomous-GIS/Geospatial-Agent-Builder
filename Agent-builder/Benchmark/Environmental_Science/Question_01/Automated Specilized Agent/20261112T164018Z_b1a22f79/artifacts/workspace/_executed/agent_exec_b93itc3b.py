import os,pandas as pd,geopandas as gpd,numpy as np
D=os.environ['AGENT_DATA_DIR']; c=pd.read_csv(os.path.join(D,'epa_pm25_2024_panjny_candidate_rows.csv')); e=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg'))
c['site_key']=c.site_key.astype(str); e['site_id']=e.site_id.astype(str)
for st, pref in [('NJ','34'),('NY','36'),('PA','42')]:
 ee=e[e.site_id.str.startswith(pref)]; print(st,len(ee))
# closest candidate rows in each site across criteria
rows=[]
for _,m in e.iterrows():
 xx=c[c.site_key==m.site_id].copy()
 xx['diff']=(xx['Arithmetic Mean']-m.pm25_ug_m3).abs()
 q=xx.sort_values('diff').iloc[0]
 rows.append((m.site_id,m.pm25_ug_m3,q['diff'],q['Sample Duration'],q['Pollutant Standard'],q['Metric Used'],q['Observation Percent'],q.POC,q['Completeness Indicator']))
r=pd.DataFrame(rows,columns=['id','val','diff','dur','std','metric','pct','poc','complete'])
print('closest row diff max',r['diff'].max(),'exact count',(r['diff']<0.00001).sum(),'dur',r.dur.value_counts().to_dict(),'completeness',r.complete.value_counts().to_dict(),'poc counts',r.poc.value_counts().to_dict())
print('selected candidate type by state')
print(r.assign(st=r.id.str[:2]).groupby(['st','dur','std','metric']).size().to_string())
print('non-exact examples')
print(r[r['diff']>=0.00001].head(15).to_string(index=False))
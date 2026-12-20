import os,pandas as pd,geopandas as gpd,numpy as np
D=os.environ['AGENT_DATA_DIR']; c=pd.read_csv(os.path.join(D,'epa_pm25_2024_panjny_candidate_rows.csv')); e=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg')); c['site_key']=c.site_key.astype(str)
amb=[]; dur_count={}
for _,r in e.iterrows():
 x=c[(c.site_key==str(r.site_id)) & (np.isclose(c['Arithmetic Mean'],r.pm25_ug_m3,atol=1e-8))]
 ds=sorted(x['Sample Duration'].dropna().unique())
 for d in ds: dur_count[d]=dur_count.get(d,0)+1
 if len(ds)>1: amb.append((r.site_id,ds))
print('sites with exact source match duration categories:',dur_count,'ambiguous duration sites:',len(amb),amb[:10])

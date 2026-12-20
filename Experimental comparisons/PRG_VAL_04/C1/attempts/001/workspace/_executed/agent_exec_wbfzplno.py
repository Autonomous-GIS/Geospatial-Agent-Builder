import os,runpy,pandas as pd, geopandas as gpd, numpy as np
w=os.environ['AGENT_WORKSPACE']; runpy.run_path(w+'/analysis.py',run_name='__main__')
r=pd.read_csv(w+'/results.csv'); print(r.to_string(index=False))
d=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/acs_pa.csv'); geo=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/tracts_pa.gpkg', layer='tracts')
a=set(d.loc[(d.state==42)&(d.county==27),'GEOID'].astype('uint64').astype(str))
b=set(geo.loc[geo.GEOID.str.startswith('42027'),'GEOID'])
print('ID equality',len(a),len(b),a==b,'only tab',len(a-b),'only geom',len(b-a))

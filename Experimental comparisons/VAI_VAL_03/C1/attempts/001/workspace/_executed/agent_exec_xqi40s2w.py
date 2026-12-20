import pandas as pd, geopandas as gpd, os
base=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(os.path.join(base,'hospitals.csv'),low_memory=False)
wa=h[h.state.str.upper().eq('WA') & h.status.str.upper().eq('OPEN')]
print('dup hospital id',wa.hospital_id.duplicated().sum(),'dups records',wa[wa.hospital_id.duplicated(False)].to_string(index=False))
g=gpd.read_file(os.path.join(base,'tracts_wa.gpkg'))
k=g[g.GEOID.str.startswith('53033')]
print('king gpkg',len(k),'dupe',k.GEOID.duplicated().sum())
a=pd.read_csv(os.path.join(base,'acs_wa.csv'),dtype={'GEOID':str})
ak=a[a.GEOID.str.startswith('53033')]
print('acs/geog set diff',len(set(ak.GEOID)-set(k.GEOID)),len(set(k.GEOID)-set(ak.GEOID)))

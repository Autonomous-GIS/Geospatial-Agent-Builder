import os, geopandas as gpd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(D/'counties.geojson'); c['GEOID']=c.GEOID.astype(str).str.zfill(5); t=gpd.read_file(D/'tracts_pa.gpkg'); t['GEOID']=t.GEOID.astype(str).str.zfill(11); t['co']=t.GEOID.str[:5]
for gid in ['42049','42129']:
 row=c[c.GEOID==gid].iloc[0]; ts=t[t.co==gid]; print('\n',gid,row[['GEOID','NAME','CENSUSAREA']].to_dict(),'n',len(ts),'raw county bounds',row.geometry.bounds,'tract union bounds',ts.total_bounds)
 print('tracts first',ts[['GEOID','NAME','ALAND','AWATER','geometry']].drop(columns='geometry').head().to_string(index=False))
 print('county WKT start',row.geometry.wkt[:300]);

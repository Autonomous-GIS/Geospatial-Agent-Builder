import os,pandas as pd, geopandas as gpd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(W/'county_reconciliation.csv'); print(df.sort_values('symmetric_difference_km2',ascending=False)[['county_geoid','county_name','tract_union_area_km2','county_geometry_area_km2','tract_outside_county_km2','county_uncovered_by_tracts_km2','symmetric_difference_km2']].head(12).to_string(index=False))
# Check bounds center and area in original CRS for selected
tr=gpd.read_file(D/'tracts_pa.gpkg'); co=gpd.read_file(D/'counties.geojson'); co['GEOID']=co.GEOID.astype(str).str.zfill(5); tr['GEOID']=tr.GEOID.astype(str).str.zfill(11); tr['co']=tr.GEOID.str[:5]
for gid in ['42045','42119','42003','42101']:
 c=co[co.GEOID==gid].to_crs(5070); t=tr[tr.co==gid].to_crs(5070); u=t.geometry.union_all(); print(gid,'areas',c.geometry.area.sum()/1e6,u.area/1e6,'bounds',c.total_bounds,u.bounds,'count',len(t))

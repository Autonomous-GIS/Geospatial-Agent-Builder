import geopandas as gpd, pathlib, os
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(r/'counties.geojson'); t=gpd.read_file(r/'tracts_fl.gpkg')
print(c[['GEOID','NAME','STATEFP','COUNTYFP']].query("GEOID=='12086'").to_string(index=False))
d=t[(t.STATEFP=='12')&(t.COUNTYFP=='086')].copy()
print('tract count',len(d),'geoid unique',d.GEOID.nunique(),'bounds',d.total_bounds,'geoid span',d.GEOID.min(),d.GEOID.max())
print('county CRS',c.crs,'tract CRS',t.crs)
print('selected valid',d.geometry.is_valid.value_counts().to_dict(),'empty',d.geometry.is_empty.sum(),'areas geom deg',d.geometry.area.sum())
print(d[['GEOID','NAME','ALAND','AWATER']].head().to_string(index=False))
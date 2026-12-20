import geopandas as gpd, os, fiona
D=os.environ['AGENT_DATA_DIR']
tr=gpd.read_file(os.path.join(D,'tracts_pa.gpkg'),where="COUNTYFP = '027'")
print('tracts',len(tr),tr[['GEOID','NAMELSAD']].head().to_string(index=False),tr.crs)
co=gpd.read_file(os.path.join(D,'counties.geojson'))
print('county cols',list(co.columns),'crs',co.crs,'n',len(co))
print(co[co.astype(str).apply(lambda c:c.str.contains('Centre|42027',case=False).any(),axis=1)].drop(columns='geometry').head().to_string(index=False))
print('roads layers meta')
print(fiona.open(os.path.join(D,'roads_pa.gpkg')).schema)

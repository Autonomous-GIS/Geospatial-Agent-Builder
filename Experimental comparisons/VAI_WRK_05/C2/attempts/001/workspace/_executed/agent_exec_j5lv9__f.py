import geopandas as gpd,os
r=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_wa.gpkg')
d=r[r.LINEARID.isin(r.LINEARID[r.duplicated('LINEARID',False)].unique())]
print('dupe exactly WKB same fraction',d.groupby('LINEARID').geometry.apply(lambda s: len(set(g.wkb for g in s))==1).mean())
# target vicinity rows within target county polygons compare count after county-specific vs total

import json, os, geopandas as gpd
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR']); j=json.load(open(b/'counties.geojson')); print(j['crs'])
f=[x for x in j['features'] if x['properties'].get('GEOID')=='48453'][0]
print(f['geometry']['type'],f['geometry']['coordinates'][0][0][:3])
ct=gpd.GeoDataFrame.from_features([f],crs='EPSG:4326'); print(ct.crs,ct.total_bounds)
tr=gpd.read_file(b/'tracts_tx.gpkg',layer='tracts',columns=['GEOID','geometry']); tr=tr[tr.GEOID.astype(str).str.startswith('48453')]
print(tr.total_bounds)
ct2=ct.to_crs('EPSG:26914').geometry.iloc[0]; tp=tr.to_crs('EPSG:26914'); pts=tp.geometry.representative_point()
print('outside',sum(not ct2.buffer(2).covers(x) for x in pts))
for i in [k for k,x in enumerate(pts) if not ct2.buffer(2).covers(x)][:3]: print(tr.iloc[i].GEOID,pts.iloc[i],ct2.distance(pts.iloc[i]),ct2.bounds)

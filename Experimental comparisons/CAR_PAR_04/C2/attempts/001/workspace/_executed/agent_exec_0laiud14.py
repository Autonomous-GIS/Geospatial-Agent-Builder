import os,geopandas as gpd,pandas as pd,json
from shapely.geometry import shape
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(base/'hospitals.csv'); s=d[(d.state=='AZ')&(d.county=='Pima')&(d.status=='OPEN')]
g=json.load(open(base/'counties.geojson')); f=[x for x in g['features'] if x['properties'].get('GEOID')=='04019'][0]
poly=gpd.GeoSeries([shape(f['geometry'])],crs='OGC:CRS84').iloc[0]
for r in s.itertuples():
 p=__import__('shapely').geometry.Point(r.longitude,r.latitude)
 if not poly.intersects(p): print(r.hospital_id,r.name,r.latitude,r.longitude,r.source,'dist degrees',poly.distance(p))
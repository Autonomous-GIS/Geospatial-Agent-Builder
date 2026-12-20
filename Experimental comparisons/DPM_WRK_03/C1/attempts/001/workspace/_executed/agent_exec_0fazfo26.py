import geopandas as gpd, pandas as pd, json
from pathlib import Path
root=Path('/tmp/gis_run_hayxiu0j/input'); d=pd.read_csv(root/'hospitals.csv'); b=d[(d.state=='FL')&(d.county=='Broward')].copy()
print('versions',gpd.__version__)
print('counties CRS',json.load(open(root/'counties.geojson')).get('crs'))
print('status all raw',b.status.value_counts(dropna=False).to_dict())
print('beds',b.beds.describe().to_dict(),'nulls',b.isna().sum().to_dict())
print('names distinct',b.name.value_counts(dropna=False).to_dict())
print('duplicate ids',b.hospital_id.duplicated(keep=False).sum(),'dupe coords',b.duplicated(['latitude','longitude'],keep=False).sum(),'exact',b.duplicated(keep=False).sum())
counties=gpd.read_file(root/'counties.geojson'); c=counties[counties.GEOID=='12011']; print(c.crs,c.geometry.is_valid.to_list())
g=gpd.GeoDataFrame(b,geometry=gpd.points_from_xy(b.longitude,b.latitude),crs='EPSG:4326'); c=c.to_crs(g.crs)
print('within',g.geometry.within(c.geometry.iloc[0]).sum(),'intersects',g.geometry.intersects(c.geometry.iloc[0]).sum()); print('geom invalid coords', ((~b.longitude.between(-180,180))|(~b.latitude.between(-90,90))).sum())
print('types',b.type.value_counts().to_dict())

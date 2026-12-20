import os,pathlib,json,pandas as pd,geopandas as gpd
from PIL import Image
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(root/'hospitals.csv'); counties=gpd.read_file(root/'counties.geojson')
metro=['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise']
sel=df[(df.state=='TX') & df.county.isin(metro)].copy()
pts=gpd.GeoDataFrame(sel,geometry=gpd.points_from_xy(sel.longitude,sel.latitude),crs=4326)
poly=counties[(counties.STATEFP.astype(str).str.zfill(2)=='48')&counties.NAME.isin(metro)]
j=gpd.sjoin(pts,poly[['NAME','geometry']],how='left',predicate='within')
mis=j[j.county.ne(j.NAME)]
print('mismatches',mis[['hospital_id','county','NAME']].to_dict('records'))
print('n county',j.groupby('NAME').size().reindex(metro).to_dict())
print('extent',pts.total_bounds,'attrs',sel.status.value_counts().to_dict(),'all target coords finite',sel[['latitude','longitude']].notna().all().all(),'type unique',sel.type.nunique())
for fn in ['dfw_initial_map.png','dfw_hospitals_map.png','map_comparison.png']:
 im=Image.open(ws/fn);print(fn,im.size,im.mode,(ws/fn).stat().st_size)

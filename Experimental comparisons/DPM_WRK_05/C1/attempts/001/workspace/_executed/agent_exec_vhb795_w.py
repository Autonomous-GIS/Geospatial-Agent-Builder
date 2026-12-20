import os,pathlib,geopandas as gpd,pandas as pd
from pyproj import Geod
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE']); geod=Geod(ellps='WGS84')
c=gpd.read_file(D/'counties.geojson'); c=c[c.STATEFP=='53'].to_crs('EPSG:4326'); union=c.geometry.union_all()
r=gpd.read_file(D/'roads_wa.gpkg',layer='roads',where="state_code = 'WA'",engine='fiona').to_crs('EPSG:4326')
def length(s):return sum(geod.geometry_length(x) for x in s if x is not None and not x.is_empty)/1000
allkm=length(r.geometry); inc=length(r.geometry.intersection(union))
pdout=pd.read_csv(W/'county_roads.csv'); gpkg=gpd.read_file(W/'county_roads.gpkg',layer='county_roads')
print('source road records',len(r),'source total geod km',allkm,'inside counties km',inc,'outside km',allkm-inc,'outside pct',100*(allkm-inc)/allkm)
print('population',pdout.population_2024.sum(),'road total',pdout.road_length_km.sum())
print('rate min',pdout.loc[pdout.road_km_per_1000_population.idxmin(),['county_name','road_length_km','population_2024','road_km_per_1000_population']].to_dict())
print('rate max',pdout.loc[pdout.road_km_per_1000_population.idxmax(),['county_name','road_length_km','population_2024','road_km_per_1000_population']].to_dict())
print('geom',gpkg.crs,'valid',gpkg.geometry.is_valid.all(),'rows',len(gpkg),'csv cols',pdout.columns.to_list())
print('RTTYP missing',r.RTTYP.isna().sum(), 'IDs repeated records',r.LINEARID.duplicated().sum(),'unique',r.LINEARID.nunique())
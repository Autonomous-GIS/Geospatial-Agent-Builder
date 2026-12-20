import os, geopandas as gpd, pandas as pd, numpy as np, rasterio, rasterio.features, rasterio.windows
from shapely.geometry import mapping
from pyproj import CRS
b=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
counties=gpd.read_file(b+'/counties.geojson'); counties=counties[counties.STATEFP=='04'].copy().to_crs('EPSG:5070')
counties['area_land_km2']=counties.CENSUSAREA*2.589988110336
roads=gpd.read_file(b+'/roads_az.gpkg'); print('in',len(roads))
# Remove exact duplicate line records only within the same county assignment.
roads['geomkey']=roads.geometry.to_wkb(); before=len(roads); roads=roads.drop_duplicates(['county_geoid','geomkey']).drop(columns='geomkey').copy(); print('dedup',before-len(roads),len(roads))
roads=roads.to_crs('EPSG:5070')
# Clip each county's assigned road records to its mapped county boundary; measure in projected metres.
allparts=[]
for _, co in counties.iterrows():
 g=roads[roads.county_geoid==co.GEOID].copy()
 if not len(g): continue
 g=gpd.clip(g,co.geometry)
 g=g[g.geometry.notna() & ~g.geometry.is_empty].copy()
 g['length_m']=g.geometry.length
 allparts.append(g[['county_geoid','MTFCC','length_m']])
print('clipped feat',sum(map(len,allparts)))
cl=pd.concat(allparts,ignore_index=True)
veh={'S1100','S1200','S1400','S1500','S1630','S1640','S1730','S1740','S1750','S1780'}
cl['is_road']=cl.MTFCC.isin(veh)
agg=cl[cl.is_road].groupby('county_geoid').length_m.sum().div(1000).rename('road_km')
print('roads lengths',agg.round(1).to_dict())
print('included total',cl.loc[cl.is_road,'length_m'].sum()/1000, 'excluded',cl.loc[~cl.is_road].groupby('MTFCC').length_m.sum().div(1000).round(1).to_dict())

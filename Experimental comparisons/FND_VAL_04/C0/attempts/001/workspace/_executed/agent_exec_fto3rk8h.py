import geopandas as gpd, pandas as pd, numpy as np, json, os, shapely, time
from shapely.geometry import shape
p=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
roads=gpd.read_file(os.path.join(p,'roads_wa.gpkg')); tracts=gpd.read_file(os.path.join(p,'tracts_wa.gpkg'))
county_feat=next(x for x in json.load(open(os.path.join(p,'counties.geojson')))['features'] if x['properties']['GEOID']=='53033')
county= gpd.GeoSeries([shape(county_feat['geometry'])],crs='EPSG:4326').to_crs('EPSG:32610').iloc[0]
king=roads[roads.county_geoid.eq('53033')].copy().to_crs('EPSG:32610').reset_index(drop=True)
kt=tracts[tracts.GEOID.str.startswith('53033')].copy().to_crs('EPSG:32610').sort_values('GEOID').reset_index(drop=True)
# clip roads against county boundary
clipped=shapely.intersection(king.geometry.array,county)
king['geom_clip']=clipped
king['len_raw_m']=shapely.length(king.geometry.array)
king['len_clip_m']=shapely.length(clipped)
print('county clip geom types',pd.Series(shapely.get_type_id(clipped)).value_counts().to_dict())
print('direct clipped km',king.len_clip_m.sum()/1000,'raw km',king.len_raw_m.sum()/1000,'diff km', (king.len_raw_m.sum()-king.len_clip_m.sum())/1000)
print('features changed',np.sum(np.abs(king.len_raw_m-king.len_clip_m)>0.01),'zero after clip',np.sum(king.len_clip_m==0))
print('duplicate LINEARID',king.LINEARID.duplicated().sum(),'duplicate full geometry WKB',pd.Series([x.wkb for x in king.geometry]).duplicated().sum())
print('types',king.RTTYP.value_counts(dropna=False).to_dict())
print('tracts land?')
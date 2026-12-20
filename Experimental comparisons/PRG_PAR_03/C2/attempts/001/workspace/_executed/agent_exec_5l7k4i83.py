import geopandas as gpd, pandas as pd, os
from pathlib import Path
from shapely.geometry import Point
root=Path(os.environ['AGENT_DATA_DIR']); gdf=gpd.read_file(root/'counties.geojson'); t=gdf[gdf.GEOID.astype(str)=='48453'].copy(); print(gdf.crs, len(gdf),t.crs,t.geometry.is_valid.sum(),t.geometry.iloc[0].geom_type)
d=pd.read_csv(root/'hospitals.csv'); x=d[(d.state.str.upper()=='TX')&(d.county.str.upper()=='TRAVIS')&(d.status.str.upper()=='OPEN')].copy(); print('selected',len(x),'duplicates',x.hospital_id.duplicated().sum(),'coords null',x[['latitude','longitude']].isna().any(axis=1).sum())
pts=gpd.GeoDataFrame(x,geometry=gpd.points_from_xy(x.longitude,x.latitude),crs='EPSG:4326').to_crs('EPSG:32614'); county=t.to_crs('EPSG:32614').geometry.iloc[0]; x['inside']=pts.geometry.apply(county.covers).values; x['dist']=pts.geometry.distance(county.boundary).values
print(x[['hospital_id','name','inside','dist']].sort_values('dist').to_string(index=False)); print('at 0',sum(x['dist']<=0),'at 10',sum(x['dist']<=10),'outside',sum(~x.inside))
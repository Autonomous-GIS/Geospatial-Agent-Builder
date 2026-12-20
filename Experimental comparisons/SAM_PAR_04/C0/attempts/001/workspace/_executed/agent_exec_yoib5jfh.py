import geopandas as gpd,pandas as pd, numpy as np, os
D=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(D+'/counties.geojson'); county=c[c.GEOID=='42027'].to_crs(26918).geometry.iloc[0]
h=pd.read_csv(D+'/hospitals.csv'); h=h[(h.state=='PA')&(h.county=='Centre')&(h.status=='OPEN')].copy()
h['geometry']=gpd.points_from_xy(h.longitude,h.latitude); hp=gpd.GeoDataFrame(h,geometry='geometry',crs=4326).to_crs(26918)
roads=gpd.read_file(D+'/roads_pa.gpkg',where="county_geoid = '42027'").to_crs(26918)
roads['geometry']=roads.geometry.intersection(county)
roads=roads[~roads.geometry.is_empty & roads.geometry.notna()]
print('county area km2',county.area/1e6,'hospital county-contained',[(x.name,county.covers(x.geometry)) for x in hp.itertuples()])
res=[]
for rad in [500,1000]:
 for row in hp.itertuples():
  buf=row.geometry.buffer(rad,quad_segs=64)
  # cut roads in buffer and sum
  lens=roads.geometry.intersection(buf).length.sum()
  res.append({'hospital_id':row.hospital_id,'name':row.name,'radius':rad,'len_km':lens/1000,'density':(lens/1000)/(buf.area/1e6),'area':buf.area/1e6})
df=pd.DataFrame(res)
for metric in ['len_km','density']:
 df[metric+'_rank']=df.groupby('radius')[metric].rank(method='min',ascending=False).astype(int)
print(df.to_string(index=False))
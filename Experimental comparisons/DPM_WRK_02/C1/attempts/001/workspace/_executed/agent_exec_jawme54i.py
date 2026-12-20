import geopandas as gpd, pandas as pd, os
w=os.environ['AGENT_WORKSPACE']; b=os.environ['AGENT_DATA_DIR']
o=gpd.read_file(os.path.join(w,'maricopa_roads_by_tract.gpkg'),layer='roads_by_tract')
t=gpd.read_file(os.path.join(b,'tracts_az.gpkg'),layer='tracts');t=t[t.GEOID.astype(str).str.startswith('04013')][['GEOID','NAME','NAMELSAD']].copy();t['GEOID']=t.GEOID.astype(str)
agg=o.groupby('tract_geoid').agg(road_piece_count=('road_piece_id','size'),unique_linearid_count=('LINEARID','nunique'),total_road_length_m=('length_m','sum')).reset_index();agg['tract_geoid']=agg.tract_geoid.astype(str)
i=t.rename(columns={'GEOID':'tract_geoid','NAME':'tract_name','NAMELSAD':'tract_namelsad'}).merge(agg,on='tract_geoid',how='left')
i[['road_piece_count','unique_linearid_count']]=i[['road_piece_count','unique_linearid_count']].fillna(0).astype('int64');i['total_road_length_m']=i.total_road_length_m.fillna(0.0);i['total_road_length_km']=i.total_road_length_m/1000;i['total_road_length_mi']=i.total_road_length_m/1609.344;i=i.sort_values('tract_geoid')
i.to_csv(os.path.join(w,'tract_road_inventory.csv'),index=False,float_format='%.6f')
with open(os.path.join(w,'tract_road_inventory.csv')) as f: print(f.readline().strip());print(f.readline().strip())
check=pd.read_csv(os.path.join(w,'tract_road_inventory.csv'),dtype={'tract_geoid':'string'});print('ids',check.tract_geoid.iloc[0],len(check),check.road_piece_count.sum(),'m',check.total_road_length_m.sum())
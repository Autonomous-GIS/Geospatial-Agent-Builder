import os, pathlib, pandas as pd, pyogrio
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_tx.gpkg')
df=pd.read_csv(w/'tx_roads_by_county.csv',dtype={'county_geoid':str})
key=df.loc[df.road_count.idxmax(),'county_geoid']; sub=pyogrio.read_dataframe(p,layer='roads',where=f"county_geoid = '{key}'")
calc=sub.to_crs('EPSG:3083').geometry.length.sum()/1000; row=df.set_index('county_geoid').loc[key]
print(key,len(sub),int(row.road_count),calc,row.mapped_road_length_km,calc-row.mapped_road_length_km)
print('set valid',set(df.county_geoid)==set(pyogrio.read_dataframe(p,layer='roads',columns=['county_geoid'],read_geometry=False)['county_geoid'].unique()))
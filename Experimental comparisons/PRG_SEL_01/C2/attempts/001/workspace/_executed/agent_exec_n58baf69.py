import os, pathlib, pandas as pd, json, pyogrio, geopandas as gpd, numpy as np
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_tx.gpkg')
df=pd.read_csv(w/'tx_roads_by_county.csv'); prof=json.loads((w/'resource_profile.json').read_text())
print(df.shape,df.columns.tolist())
print('counts sum',df.road_count.sum(),'unique key',df.county_geoid.nunique(),'keys length',df.county_geoid.astype(str).str.len().value_counts().to_dict())
print('length total',df.mapped_road_length_km.sum(),'minmax',df.mapped_road_length_km.min(),df.mapped_road_length_km.max(),'nulls',df.isna().sum().to_dict())
print('profile',prof['result'],prof['timing_seconds'],prof['resource'])
# independent sample check of a selected county via fully read subset keyed attribute, then project and compare
key=df.sort_values('road_count',ascending=False).iloc[0].county_geoid
sub=pyogrio.read_dataframe(p,layer='roads',where=f"county_geoid = '{key}'")
calc=sub.to_crs('EPSG:3083').geometry.length.sum()/1000
row=df.set_index('county_geoid').loc[key]
print('sample county',key,'features source/output',len(sub),row.road_count,'length independently/output',calc,row.mapped_road_length_km,'diff',calc-row.mapped_road_length_km)
print('county GEOID validity',bool(df.county_geoid.astype(str).str.fullmatch(r'48\d{3}').all()),'completeness bounds',df.filter(like='completeness').min().min(),df.filter(like='completeness').max().max())
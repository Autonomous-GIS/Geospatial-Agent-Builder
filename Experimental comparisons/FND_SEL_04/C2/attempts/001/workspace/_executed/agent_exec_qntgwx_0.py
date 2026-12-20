import os, geopandas as gpd, pandas as pd, numpy as np, json, math
W=os.environ['AGENT_WORKSPACE']; p=W+'/county_indicators.csv'; d=pd.read_csv(p,dtype={'GEOID':str})
# Keep valid land-cover context, remove non-comparable developed-area numerator/denominator ratio; no feature clipping to built-up footprint was performed.
d=d.drop(columns=['vehicle_road_km_per_100_km2_developed','vehicle_road_km_per_100_km2_developed_low_rank'])
# aliases/low-quartile flags
for col in ['road_length_all_mapped_km','vehicle_road_km_per_100_km2','vehicle_road_km_per_1000_residents']:
 d[col+'_bottom_quartile']=d[col+'_low_rank']<=4
# ensure ID preserves leading zeros
d['GEOID']=d.GEOID.astype(str).str.zfill(5)
d.to_csv(p,index=False,float_format='%.5f')
print('output',d.shape,d.columns.tolist())
for m in ['road_length_all_mapped_km','vehicle_road_km_per_100_km2','vehicle_road_km_per_1000_residents','vehicle_road_km_per_100_km2_nonwater']:
 print(m, d.nsmallest(4,m)[['NAME',m,m+'_low_rank']].to_dict('records'))
# independently check hand arithmetic/sample and ranking; ratios
x=d.loc[d.GEOID=='04011'].iloc[0]
print('Greenlee hand',x.road_length_vehicle_oriented_km/x.county_area_km2*100,x.road_length_vehicle_oriented_km/x.population_2024*1000)
print('rank range', {c:[int(d[c].min()),int(d[c].max()),int(d[c].nunique())] for c in d if c.endswith('_low_rank')})
print('nonwater top quartile match',d.nsmallest(4,'vehicle_road_km_per_100_km2').NAME.tolist()==d.nsmallest(4,'vehicle_road_km_per_100_km2_nonwater').NAME.tolist())
print('sample csv line',open(p).read().splitlines()[:2])
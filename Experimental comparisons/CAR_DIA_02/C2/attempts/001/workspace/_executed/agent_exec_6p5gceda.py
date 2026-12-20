import pandas as pd, geopandas as gpd, numpy as np, pathlib, os, json, struct
from PIL import Image
work=pathlib.Path(os.environ['AGENT_WORKSPACE']); root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(work/'tract_road_values.csv',dtype={'GEOID':str})
tr=gpd.read_file(root/'tracts_az.gpkg',layer='tracts',where="STATEFP='04' AND COUNTYFP='005'")
r=gpd.read_file(root/'roads_az.gpkg',layer='roads',where="county_geoid='04005'")
included=r[r.MTFCC.str.startswith('S1') & r.MTFCC.ne('S1820')]
# Validation
assert len(df)==39 and df.GEOID.is_unique and df.GEOID.nunique()==tr.GEOID.nunique()
assert set(df.GEOID)==set(tr.GEOID)
assert df[['road_length_km','land_area_km2','road_length_km_per_land_km2']].notna().all().all()
assert (df.land_area_km2>0).all() and (df.road_length_km>0).all()
calc=df.road_length_km/df.land_area_km2
print('calc max delta csv rounding',float((calc-df.road_length_km_per_land_km2).abs().max()))
print('roads included',len(included),'unique LINEARID',included.LINEARID.nunique(),'codes',included.MTFCC.value_counts().sort_index().to_dict())
print('excluded rows',len(r)-len(included),'excluded codes',r.loc[~r.index.isin(included.index),'MTFCC'].value_counts().to_dict())
print('length sum',df.road_length_km.sum(),'density min median max',df.road_length_km_per_land_km2.min(),df.road_length_km_per_land_km2.median(),df.road_length_km_per_land_km2.max())
print('rank corr',df.density_quintile.corr(df.total_length_quintile,method='spearman'))
print('spearman metric',df.road_length_km_per_land_km2.corr(df.road_length_km,method='spearman'))
print('cross tab\n',pd.crosstab(df.density_quintile,df.total_length_quintile).to_string())
print('density q5 x totals',pd.crosstab(df.density_quintile,df.total_length_quintile).loc[5].to_dict())
print('total q5 x density',pd.crosstab(df.density_quintile,df.total_length_quintile)[5].to_dict())
img=Image.open(work/'coconino_road_map.png'); print('image',img.size,img.mode,'filesizes',[(p.name,p.stat().st_size) for p in [work/'coconino_road_map.png',work/'tract_road_values.csv']])

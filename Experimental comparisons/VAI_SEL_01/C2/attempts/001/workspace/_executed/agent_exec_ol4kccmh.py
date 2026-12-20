import os,pandas as pd,geopandas as gpd,numpy as np
from pathlib import Path
from shapely.ops import unary_union
D=Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(D/'tracts_az.gpkg'); c=gpd.read_file(D/'counties.geojson'); h=pd.read_csv(D/'hospitals.csv')
mar=t[(t.STATEFP.astype(str).str.zfill(2)=='04')&(t.COUNTYFP.astype(str).str.zfill(3)=='013')].to_crs(4326)
c['GEOID5']=c.GEOID.astype(str).str.zfill(5); mc=c[c.GEOID5=='04013']
print('county polygon match count',len(mc),'tracts',len(mar),'tracts within/covered',sum(mc.geometry.iloc[0].covers(g) for g in mar.geometry))
print('point coords missing AZ',h[h.state=='AZ'][['longitude','latitude']].isna().any(axis=1).sum(),'coordinate bounds plausibility all AZ',h[h.state=='AZ'].longitude.between(-115,-108).all(),h[h.state=='AZ'].latitude.between(31,38).all())
# nearest facility county tallies
out=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'maricopa_indicator_comparison.csv')
print('nearest hospital all-type county counts',out.nearest_open_hospital_any_county.value_counts().head().to_dict())
print('nearest acute county counts',out.nearest_open_general_acute_or_critical_county.value_counts().head().to_dict())
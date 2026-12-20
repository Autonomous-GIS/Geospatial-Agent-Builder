import os, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR']); o=pd.read_csv(W/'maricopa_indicator_comparison.csv',dtype={'GEOID':str}); t=gpd.read_file(D/'tracts_az.gpkg'); t=t[(t.STATEFP.astype(str).str.zfill(2)=='04')&(t.COUNTYFP.astype(str).str.zfill(3)=='013')].copy(); t['GEOID']=t.GEOID.astype(str).str.zfill(11); tp=t.to_crs(26912); area=tp.set_index('GEOID').geometry.area/1e6
q=o.head(15).set_index('GEOID').join(area.rename('area_sqkm')); print(q[['NAMELSAD','nearest_open_general_acute_or_critical_km','centroid_inside_tract','centroid_to_representative_point_km','area_sqkm']].to_string())
print('area quantiles',area.quantile([0,.5,.9,.95,.99,1]).to_dict())
print('large area >100 sqkm',int((area>100).sum()),'areas top',area.nlargest(8).to_dict())

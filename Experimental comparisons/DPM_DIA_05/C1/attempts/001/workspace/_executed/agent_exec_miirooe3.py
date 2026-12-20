import geopandas as gpd, shapely, numpy as np, pandas as pd, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); allr=gpd.read_file(D/'roads_wa.gpkg',layer='roads'); allr=allr.to_crs(32610)
king=gpd.read_file(D/'counties.geojson'); king=king[king.GEOID=='53033'].to_crs(32610).geometry.iloc[0]
# spatial index candidates geometries that intersect polygon
idx=allr.sindex.query(king,predicate='intersects')
cand=allr.iloc[idx].copy(); print('cand',len(cand),cand.county_geoid.value_counts().head(10).to_dict())
other=cand[cand.county_geoid!='53033'].copy()
inside=shapely.intersection(np.array(other.geometry.values,dtype=object),king)
inlen=shapely.length(inside)
print('other counties intersect king',len(other),'nonzero interior length',sum(inlen>0.01),'total inside m',inlen.sum())
print(other.assign(in_m=inlen).loc[inlen>0.01,['LINEARID','FULLNAME','county_geoid','in_m']].groupby('county_geoid').agg(n=('LINEARID','size'),m=('in_m','sum')).sort_values('m',ascending=False).head(15))

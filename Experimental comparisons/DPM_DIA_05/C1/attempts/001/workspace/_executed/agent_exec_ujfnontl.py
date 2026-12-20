# summarize boundary outliers and geometry details
import geopandas as gpd, shapely, numpy as np, pandas as pd, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); roads=gpd.read_file(D/'roads_wa.gpkg',layer='roads',where="county_geoid = '53033'")
r=roads.to_crs(32610); king=gpd.read_file(D/'counties.geojson'); king=king[king.GEOID=='53033'].to_crs(32610).geometry.iloc[0]
out=shapely.length(shapely.difference(np.array(r.geometry.values,dtype=object),king));
r['outside_m']=out
print('outside bins',pd.cut(r.loc[r.outside_m>0.01,'outside_m'],[0,1,10,100,1000,10000,1e9]).value_counts().sort_index().to_dict())
print(r.nlargest(12,'outside_m')[['LINEARID','FULLNAME','RTTYP','MTFCC','outside_m']].to_string(index=False))
# length features repeated groups: same normalized geometry differing attrs?
raw=[shapely.to_wkb(shapely.normalize(g)) for g in r.geometry]
r['k']=raw
rep=r[r.k.duplicated(False)].sort_values('k')
print('repeat attr differences records',rep.groupby('k')[['FULLNAME','RTTYP','MTFCC','county_geoid']].nunique().max().to_dict())
print(rep.head(8)[['LINEARID','FULLNAME','RTTYP','MTFCC','outside_m']].to_string(index=False))

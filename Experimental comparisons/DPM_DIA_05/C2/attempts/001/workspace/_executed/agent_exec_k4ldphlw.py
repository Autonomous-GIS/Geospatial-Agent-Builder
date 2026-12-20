import geopandas as gpd, pandas as pd, shapely, os, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); roads=gpd.read_file(D/'roads_wa.gpkg',layer='roads'); k=roads[roads.county_geoid=='53033'].copy().reset_index(drop=True); kp=k.to_crs(2926); ct=gpd.read_file(D/'counties.geojson'); pp=gpd.GeoSeries([ct[ct.GEOID=='53033'].geometry.iloc[0]],crs=4326).to_crs(2926).iloc[0]; g=kp.geometry.array
out=shapely.difference(g,pp); ol=shapely.length(out); ins=shapely.intersects(g,pp); dist=shapely.distance(g,pp); total=shapely.length(g)
k['out_ft']=ol; k['len_ft']=total; k['intersects']=ins; k['dist_ft']=dist
cols=['LINEARID','FULLNAME','RTTYP','MTFCC','county_geoid','len_ft','out_ft','dist_ft','intersects']
print('top outside')
print(k.nlargest(15,'out_ft')[cols].to_string(index=False))
print('\nnonintersect nearest and far')
print(k[~k.intersects].nsmallest(8,'dist_ft')[cols].to_string(index=False));print(k[~k.intersects].nlargest(8,'dist_ft')[cols].to_string(index=False))
print('\noutside bins rows',pd.cut(k.out_ft,[0,1,100,1000,5280,52800,np.inf]).value_counts().sort_index().to_dict())
# unique combinations duplicate geometry IDs and attributes
from collections import defaultdict
n=[shapely.normalize(x).wkb for x in k.to_crs(4326).geometry]
groups=defaultdict(list)
for i,key in enumerate(n):groups[key].append(i)
for inds in [v for v in groups.values() if len(v)>1][:8]:
 print('dup group',[(k.loc[i,'LINEARID'],k.loc[i,'FULLNAME'],k.loc[i,'MTFCC'],k.loc[i,'RTTYP']) for i in inds])

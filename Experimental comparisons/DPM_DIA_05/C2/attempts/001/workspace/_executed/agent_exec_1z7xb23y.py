import geopandas as gpd, pandas as pd, shapely, os
from pathlib import Path
from collections import defaultdict
D=Path(os.environ['AGENT_DATA_DIR']); roads=gpd.read_file(D/'roads_wa.gpkg',layer='roads'); k=roads[roads.county_geoid=='53033'].copy().reset_index(drop=True); kp=k.to_crs(2926); ct=gpd.read_file(D/'counties.geojson'); pp=gpd.GeoSeries([ct[ct.GEOID=='53033'].geometry.iloc[0]],crs=4326).to_crs(2926).iloc[0]; g=kp.geometry.array
out=shapely.difference(g,pp); k['out_ft']=shapely.length(out); k['len_ft']=shapely.length(g); k['hit']=shapely.intersects(g,pp); k['dist_ft']=shapely.distance(g,pp)
cols=['LINEARID','FULLNAME','RTTYP','MTFCC','len_ft','out_ft','dist_ft','hit']
print('nonintersect nearest')
print(k[~k.hit].nsmallest(5,'dist_ft')[cols].to_string(index=False));print('farthest');print(k[~k.hit].nlargest(8,'dist_ft')[cols].to_string(index=False))
print('outside bins',pd.cut(k.out_ft,[0,1,100,1000,5280,52800,float('inf')]).value_counts().sort_index().to_dict())
n=[shapely.normalize(x).wkb for x in k.geometry]
groups=defaultdict(list)
for i,key in enumerate(n):groups[key].append(i)
for inds in [v for v in groups.values() if len(v)>1][:12]: print('dup',[(k.loc[i,'LINEARID'],k.loc[i,'FULLNAME'],k.loc[i,'MTFCC'],k.loc[i,'RTTYP']) for i in inds])
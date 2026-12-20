import geopandas as gpd, pandas as pd, numpy as np, os
from shapely.ops import unary_union
p=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(p,'tracts_az.gpkg')); r=gpd.read_file(os.path.join(p,'roads_az.gpkg'))
t=t[(t.STATEFP=='04')&(t.COUNTYFP=='005')].to_crs('EPSG:26912').reset_index(drop=True)
r=r[r.county_geoid=='04005'].to_crs('EPSG:26912').reset_index(drop=True)
# calculate internal boundary lines by union of polygon boundaries minus county exterior boundary
allb=unary_union(t.geometry.boundary.values)
county=unary_union(t.geometry.values)
internal=allb.difference(county.boundary)
print('internal boundary len km',internal.length/1000)
# roads projected total intersect internal boundaries
roadint=unary_union(r.geometry.values).intersection(internal)
print('unique road line length on tract boundaries',roadint.length/1000)
# rank stats using previous quick intersections
pairs=gpd.sjoin(r[['geometry']],t[['GEOID','geometry']],how='inner',predicate='intersects')
areas=t.set_index('GEOID').ALAND/1e6
geom=t.set_index('GEOID').geometry
ls=[]; cnt=[]
for rid,row in pairs.iterrows():
    x=row.geometry.intersection(geom.loc[row.GEOID])
    ls.append((row.GEOID,x.length/1000))
    cnt.append((row.GEOID,rid))
d=pd.DataFrame(ls,columns=['GEOID','km']).groupby('GEOID').km.sum().rename('km').to_frame().join(areas.rename('land'))
d['density']=d.km/d.land
print('sum clips',d.km.sum(),'raw',r.length.sum()/1000,'excess',d.km.sum()-r.length.sum()/1000)
print('spearman',d.km.corr(d.density,method='spearman'))
for col in ['density','km']:
 print(col,'top5',list(d[col].sort_values(ascending=False).head().index))
print('mean/median density',d.density.mean(),d.density.median(),'overall county density',d.km.sum()/d.land.sum())
print('top total data',d.sort_values('km',ascending=False)[['km','land','density']].head(5).round(2).to_string())
print('density top',d.sort_values('density',ascending=False)[['km','land','density']].head(5).round(2).to_string())
print('sums ALAND',areas.sum(),'county geometry area',county.area/1e6)

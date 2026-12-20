import geopandas as gpd, pandas as pd, numpy as np, shapely, json, os, time
from pathlib import Path
from collections import Counter
from pyproj import Transformer
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
t=time.time(); roads=gpd.read_file(D/'roads_wa.gpkg',layer='roads'); king=roads.loc[roads.county_geoid=='53033'].copy().reset_index(drop=False).rename(columns={'index':'source_fid'})
county=gpd.read_file(D/'counties.geojson'); poly=county.loc[county.GEOID.astype(str)=='53033'].geometry.iloc[0]
print('subset',len(king),'loadsecs',round(time.time()-t,1))
# projected geometries and boundary
kp=king.to_crs(2926); pp=gpd.GeoSeries([poly],crs=4326).to_crs(2926).iloc[0]
geoms=kp.geometry.array
print('types',pd.Series([g.geom_type for g in geoms]).value_counts().to_dict(),'null',king.geometry.isna().sum(),'empty',king.geometry.is_empty.sum(),'invalid',(~king.geometry.is_valid).sum())
length_ft=shapely.length(geoms); outside=shapely.difference(geoms,pp); outside_ft=shapely.length(outside); inside=shapely.intersection(geoms,pp); inside_ft=shapely.length(inside)
intersects=shapely.intersects(geoms,pp); within=shapely.covered_by(geoms,pp); dis=shapely.distance(geoms,pp)
print('total ft',length_ft.sum(),'km',length_ft.sum()*0.0003048/1000,'inside ft',inside_ft.sum(),'outside ft',outside_ft.sum(),'zero outside',sum(outside_ft<1e-6))
print('bounds categories',{'within':int(within.sum()),'intersects':int(intersects.sum()),'not intersect':int((~intersects).sum()),'outside length >1ft':int((outside_ft>1).sum()),'outside >100ft':int((outside_ft>100).sum()),'outside total miles':outside_ft.sum()/5280})
print('geodistance min max noninter',float(dis[~intersects].min()) if (~intersects).any() else None,float(dis.max()))
# repeated IDs
idcounts=king.groupby('LINEARID').size(); print('unique ids',len(idcounts),'repeated ids',int((idcounts>1).sum()),'rows repeated id',int(idcounts[idcounts>1].sum()),'max parts',idcounts.max(),'distribution',idcounts.value_counts().sort_index().head(12).to_dict())
# duplicates normalized geometry
norm=[shapely.normalize(g).wkb for g in geoms]
normcount=Counter(norm); dupgroups=[(k,v) for k,v in normcount.items() if v>1]
print('equal geometry groups rows',sum(v for k,v in dupgroups),'groups',len(dupgroups),'excess',sum(v-1 for k,v in dupgroups))
# full attr equality across duplicate geom groups, duplicated line id etc
id_by_geom={};
for i,k in enumerate(norm): id_by_geom.setdefault(k,[]).append(i)
attrdiff=0
for inds in id_by_geom.values():
 if len(inds)>1:
  cols=['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid']
  if len({tuple(king.loc[j,cols].fillna('<NULL>').astype(str)) for j in inds})>1: attrdiff+=1
print('geom equal with differing attributes groups',attrdiff)
# raw byte exact
rawcount=Counter(g.wkb for g in geoms); print('byte exact excess',sum(v-1 for v in rawcount.values() if v>1))
# exact end coordinate repetition
ends=[]
for i,g in enumerate(geoms):
 c=list(g.coords); ends.extend([(tuple(c[0]),i),(tuple(c[-1]),i)])
endcnt=Counter(x[0] for x in ends); print('endpoints',len(ends),'unique coords',len(endcnt),'shared coords >1',sum(n>1 for n in endcnt.values()),'endpoints at repeated coord',sum(n for n in endcnt.values() if n>1),'degree >=3 endpoints',sum(n>=3 for n in endcnt.values()))
print('elapsed',time.time()-t)
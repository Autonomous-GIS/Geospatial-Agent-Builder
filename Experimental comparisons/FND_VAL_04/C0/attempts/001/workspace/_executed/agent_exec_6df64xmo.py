# redo compact load and inspect worst overlap features, tract geometry validity/coverage
import geopandas as gpd,pandas as pd,numpy as np,json,os,shapely
from shapely.geometry import shape
p=os.environ['AGENT_DATA_DIR']; rds=gpd.read_file(p+'/roads_wa.gpkg'); ts=gpd.read_file(p+'/tracts_wa.gpkg'); f=next(x for x in json.load(open(p+'/counties.geojson'))['features'] if x['properties']['GEOID']=='53033'); c=gpd.GeoSeries([shape(f['geometry'])],crs=4326).to_crs(32610).iloc[0]
r=rds[rds.county_geoid.eq('53033')].to_crs(32610).reset_index(drop=True); t=ts[ts.GEOID.str.startswith('53033')].to_crs(32610).sort_values('GEOID').reset_index(drop=True)
r['clip']=shapely.intersection(r.geometry.array,c); direct=shapely.length(r['clip'].array); ids=np.flatnonzero(direct>0); rg=r['clip'].to_numpy()[ids]; tg=t.geometry.to_numpy(); pairs=shapely.STRtree(tg).query(rg,predicate='intersects'); ints=shapely.intersection(rg[pairs[0]],tg[pairs[1]]); ls=shapely.length(ints); raw=np.bincount(pairs[0],weights=ls,minlength=len(rg)); de=raw-shapely.length(rg)
for j in np.argsort(de)[-6:][::-1]:
 ri=ids[j]; ix=np.where(pairs[0]==j)[0]; print('road',ri,r.loc[ri,'LINEARID'],r.loc[ri,'FULLNAME'],'direct',direct[ri],'raw',raw[j],'diff',de[j],'n',len(ix),'tracts',[(t.iloc[pairs[1][k]].GEOID,ls[k]) for k in ix[:15]])
print('valid tracts',shapely.is_valid(tg).all(),'county covered area ratio',shapely.area(shapely.union_all(tg))/shapely.area(c),'sum area ratio',shapely.area(tg).sum()/shapely.area(c))
print('tract duplicate GEOIDs',t.GEOID.duplicated().sum())

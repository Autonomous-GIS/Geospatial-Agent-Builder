import geopandas as gpd,os,pandas as pd,numpy as np,shapely
root=os.environ['AGENT_DATA_DIR']
c=gpd.read_file(os.path.join(root,'counties.geojson'),where="GEOID='53033'").to_crs(32610)
t=gpd.read_file(os.path.join(root,'tracts_wa.gpkg'),layer='tracts',where="STATEFP='53' AND COUNTYFP='033'").to_crs(32610).sort_values('GEOID').reset_index(drop=True)
r=gpd.read_file(os.path.join(root,'roads_wa.gpkg'),layer='roads',columns=['LINEARID','FULLNAME','RTTYP','MTFCC','county_geoid'])
core={'S1100','S1200','S1400','S1630','S1640','S1730','S1740'}; r=r[r.MTFCC.isin(core)].copy().reset_index(drop=True).to_crs(32610)
cu=c.geometry.union_all(); r.geometry=shapely.intersection(r.geometry.array,cu); r=r[~r.geometry.is_empty].copy(); r=r[r.geometry.length>0].copy()
# exact geometry hashes and excess duplicate lengths
w=r.geometry.to_wkb(hex=True); groups=pd.DataFrame({'w':w,'len':r.geometry.length,'id':r.LINEARID,'code':r.MTFCC,'county':r.county_geoid,'name':r.FULLNAME}).groupby('w')
dup=groups.filter(lambda x:len(x)>1)
print('features',len(r),'exact duplicate rows',len(dup),'groups',dup.w.nunique(),'duplicated extra km', (dup.groupby('w').len.sum()-dup.groupby('w').len.first()).sum()/1000)
print('duplicate group samples',dup.groupby('w').agg(n=('w','size'),length_m=('len','first'),ids=('id',lambda x:';'.join(x.iloc[:3])),county=('county',lambda x:';'.join(x.iloc[:3])),name=('name',lambda x:';'.join(x.iloc[:3]))).head(8).to_string())
# uncovered feature line lengths vs tracts union
u=t.geometry.union_all(); uncovered=shapely.difference(r.geometry.array,u)
print('uncovered sum km',sum(g.length for g in uncovered)/1000,'features',sum(g.length>0.001 for g in uncovered),'examples bounds')
for i in np.argsort([g.length for g in uncovered])[-5:][::-1]:
 g=uncovered[i]; print(i,r.iloc[i][['LINEARID','FULLNAME','MTFCC','county_geoid']].to_dict(),round(g.length,1),round(g.distance(u),1),g.centroid.x,g.centroid.y)
print('nearest distance stats',np.percentile([g.distance(u) for g in uncovered if g.length>0.01],[0,25,50,75,90,99,100]))

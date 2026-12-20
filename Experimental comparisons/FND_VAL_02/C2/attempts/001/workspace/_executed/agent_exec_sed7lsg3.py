import os, geopandas as gpd, pandas as pd,numpy as np,shapely
root=os.environ['AGENT_DATA_DIR']
r=gpd.read_file(os.path.join(root,'roads_wa.gpkg'),layer='roads',columns=['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid'])
c=gpd.read_file(os.path.join(root,'counties.geojson'),where="STATEFP = '53'").to_crs('EPSG:32610').reset_index(drop=True)
k=r[r.county_geoid.eq('53033')].copy().to_crs('EPSG:32610').reset_index(drop=False).rename(columns={'index':'source_row_index'})
rg=k.geometry.to_numpy(); cg=c.geometry.to_numpy(); tree=shapely.STRtree(cg)
pairs=tree.query(rg,predicate='intersects'); li,ci=pairs
lens=shapely.length(shapely.intersection(rg[li],cg[ci])); L=np.zeros((len(rg),len(c)),float);np.add.at(L,(li,ci),lens)
length=shapely.length(rg); kingj=np.where(c.GEOID.to_numpy()=='53033')[0][0]; kp=L[:,kingj]/length
other=L.copy();other[:,kingj]=0; op=other.sum(axis=1)/length; mp=other.max(axis=1)/length
covered=shapely.length(shapely.intersection(rg,shapely.union_all(cg)))/length
for t in [0,.01,.5,.9,.99,.999,1]: print('King >=',t, int((kp>=t).sum()))
print('king no overlap',int((kp<.000001).sum()),'zero coverage',int((covered<.000001).sum()),'coverage <99%',int((covered<.99).sum()))
print('king <50%',int((kp<.5).sum()),'king 50-99',int(((kp>=.5)&(kp<.99)).sum()),'king 99+',int((kp>=.99).sum()))
ix=np.where((kp<.5)| (covered<.99))[0]
print('issue n',len(ix))
for i in ix[:15]:
 sort=np.argsort(L[i])[::-1][:3]; print(k.iloc[i][['source_row_index','LINEARID','FULLNAME','county_geoid']].to_dict(), 'len',round(length[i],1),'kp',round(kp[i],3),'covered',round(covered[i],3),'cntys',[(c.iloc[j].GEOID,round(L[i,j],1)) for j in sort if L[i,j]>.01], 'bounds',rg[i].bounds)
print('top other county for no king',pd.Series(c.GEOID.to_numpy()[other.argmax(axis=1)[kp<.001]]).value_counts().head().to_dict())
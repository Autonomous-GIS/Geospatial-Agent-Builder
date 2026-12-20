# summary threshold data generated afresh compactly
import os,geopandas as gpd,numpy as np,pandas as pd,shapely
root=os.environ['AGENT_DATA_DIR'];r=gpd.read_file(os.path.join(root,'roads_wa.gpkg'),layer='roads',columns=['LINEARID','county_geoid']);c=gpd.read_file(os.path.join(root,'counties.geojson'),where="STATEFP = '53'").to_crs('EPSG:32610').reset_index(drop=True); k=r[r.county_geoid=='53033'].to_crs('EPSG:32610').reset_index(drop=True); a=k.geometry.to_numpy();b=c.geometry.to_numpy();pairs=shapely.STRtree(b).query(a,predicate='intersects');i,j=pairs; vals=shapely.length(shapely.intersection(a[i],b[j])); L=np.zeros((len(a),len(b)));np.add.at(L,(i,j),vals); ll=shapely.length(a);kj=np.where(c.GEOID.to_numpy()=='53033')[0][0];kp=L[:,kj]/ll; other=L.copy();other[:,kj]=0; osum=other.sum(1)/ll;omax=other.max(1)/ll; cov=shapely.length(shapely.intersection(a,shapely.union_all(b)))/ll
for name,cond in [('King >=99%',kp>=.99),('King >=99 & coverage >=99', (kp>=.99)&(cov>=.99)),('King >=99 & other <=1%',(kp>=.99)&(osum<=.01)),('King >=99 & cover>=99 & other<=1%',(kp>=.99)&(cov>=.99)&(osum<=.01)),('King >=50%',kp>=.5),('King <50%',kp<.5),('King zero',kp<1e-6),('other > King',omax>kp+1e-9),('any other >=1%',omax>=.01),('coverage <99%',cov<.99)]: print(name,int(cond.sum()))
# percentiles/counts grouped King overlap; other candidate counts
print('sum other >0.001',int((osum>.001).sum()),' > .01',int((osum>.01).sum()))
print('rows with two counties > 1%',int(((L/ll[:,None]>.01).sum(1)>1).sum()))
print('sum intersection exceeds length by > 1m',int((L.sum(1)>ll+1).sum()))
print('short line <=10m lowKing',int(((kp<.99)&(ll<=10)).sum()),'lowKing lengths med',float(np.median(ll[kp<.99])))
for code in ['53037','53053','53061','53027','53007']:
 jx=np.where(c.GEOID.to_numpy()==code)[0][0]; cond=L[:,jx]>0.01
 print(code,c.loc[jx,'NAME'],int(cond.sum()),'associated rows nonKing',int(((L[:,jx]>ll*.5)).sum()),'total km',float(L[:,jx].sum()/1000))
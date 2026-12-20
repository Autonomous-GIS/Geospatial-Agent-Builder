import geopandas as gpd, os, pandas as pd
b=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(b+'/counties.geojson',where="GEOID='42027'"); cg=c.geometry.iloc[0]; r=gpd.read_file(b+'/roads_pa.gpkg',mask=cg); r=r[r.geometry.intersects(cg)].copy(); r['_wkb']=r.geometry.to_wkb()
g=r.groupby('_wkb').filter(lambda z:len(z)>1).groupby('_wkb')
print('collision groups',g.ngroups,'rows',sum(len(x) for _,x in g))
for field in ['FULLNAME','RTTYP','MTFCC','county_geoid']:
 print(field,'groups diff',sum(x[field].nunique(dropna=False)>1 for _,x in g),'rows in such groups',sum(len(x) for _,x in g if x[field].nunique(dropna=False)>1))
print('county diff target',int((r.county_geoid!='42027').sum()))
print('total name missing',r.FULLNAME.isna().sum())

import geopandas as gpd, os, pandas as pd
base=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(base+'/counties.geojson',where="GEOID='42027'"); cg=c.geometry.iloc[0]
r=gpd.read_file(base+'/roads_pa.gpkg',mask=cg); r=r[r.geometry.intersects(cg)].copy()
r['_wkb']=r.geometry.to_wkb()
groups=r.groupby('_wkb').filter(lambda x:len(x)>1)
print('duplicate geom rows',len(groups),'groups',groups._wkb.nunique())
print('group sizes',groups.groupby('_wkb').size().value_counts().sort_index().to_dict())
print('dup groups attributes distinct counts max', groups.groupby('_wkb')[['LINEARID','FULLNAME','RTTYP','MTFCC','county_geoid']].nunique(dropna=False).max().to_dict())
# summarize duplicated geometry cases with multiple ID and differing attrs
s=[]
for w,g in groups.groupby('_wkb'):
 s.append({'n':len(g),'ids':g.LINEARID.tolist(),'names':g.FULLNAME.tolist(),'rttyp':g.RTTYP.tolist(),'mtfcc':g.MTFCC.tolist(),'county':g.county_geoid.tolist(),'wkb':w})
print('ID dup across exact geometry',sum(len(x['ids'])>1 for x in s),'same id groups',sum(len(set(x['ids']))==1 for x in s))
for x in s[:12]: print({k:v for k,v in x.items() if k!='wkb'})

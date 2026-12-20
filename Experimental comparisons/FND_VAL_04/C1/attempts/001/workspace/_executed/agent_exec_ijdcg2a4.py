# compute additional exact duplicate handling scopes from county clipped core
import geopandas as gpd, os,pandas as pd,shapely
root=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(os.path.join(root,'counties.geojson'),where="GEOID='53033'").to_crs(32610); r=gpd.read_file(os.path.join(root,'roads_wa.gpkg'),layer='roads',columns=['LINEARID','MTFCC','county_geoid']); core={'S1100','S1200','S1400','S1630','S1640','S1730','S1740'};r=r[r.MTFCC.isin(core)].copy().to_crs(32610);r.geometry=shapely.intersection(r.geometry.array,c.geometry.union_all());r=r[~r.geometry.is_empty & (r.geometry.length>0)].copy();r['w']=r.geometry.to_wkb(hex=True);r['l']=r.geometry.length
print('repeat IDs',r.LINEARID.duplicated(False).sum(),'groups',r[r.LINEARID.duplicated(False)].LINEARID.nunique())
g=r.groupby(['LINEARID','w']).agg(n=('l','size'),l=('l','first'),county=('county_geoid','nunique'))
g=g[g.n>1]
print('duplicate same ID+geometry groups',len(g),'excess km',(g.l*(g.n-1)).sum()/1000,'multi county groups',sum(g.county>1))
# lengths duplicates by same geometry, same name/code
x=r.groupby('w').agg(n=('l','size'),l=('l','first'),ids=('LINEARID','nunique'),codes=('MTFCC','nunique'))
print('groups',sum(x.n>1),'excess km',((x.n-1)*x.l).sum()/1000,'same ID ex km', (g.l*(g.n-1)).sum()/1000)

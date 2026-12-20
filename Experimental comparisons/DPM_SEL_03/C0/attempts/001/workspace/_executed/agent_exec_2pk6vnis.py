import os,geopandas as gpd,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR'];r=gpd.read_file(D+'/roads_pa.gpkg');c=gpd.read_file(D+'/counties.geojson'); poly=c[c.GEOID=='42027'].geometry.iloc[0]; m=r.geometry.intersects(poly); x=r.loc[m].copy();
x['wkb']=x.geometry.to_wkb(); dup=x[x.wkb.duplicated(keep=False)];print('mapped duplicate rows',len(dup),'groups',dup.wkb.nunique(),'extra records',len(dup)-dup.wkb.nunique()); print(dup.county_geoid.value_counts().to_dict());
# exact duplicate repeats and union length diff compare duplicates removed using geometry WKB one each
xp=x.to_crs(26918); xp['wkb']=x.geometry.to_wkb().values; lengths=xp.geometry.length/1000; clip=xp.geometry.intersection(c[c.GEOID=='42027'].to_crs(26918).geometry.union_all()).length/1000
all=clip.sum(); unique=clip.groupby(xp.wkb).first().sum(); print('clip all, one per exact geom, difference km',all,unique,all-unique)
# Check pairs with identical full geometry but different attributes, common RTTYP/name?
g=dup.groupby('wkb').agg(n=('LINEARID','size'),idn=('LINEARID','nunique'),name_n=('FULLNAME','nunique'),rttyp_n=('RTTYP','nunique'),mtfcc_n=('MTFCC','nunique'),codes=('county_geoid',lambda x: ','.join(sorted(set(x)))));print('attributes groups count diffs', g[['idn','name_n','rttyp_n','mtfcc_n']].value_counts().head(10).to_dict());print('crosscode groups',sum(',' in z for z in g.codes))
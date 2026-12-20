import geopandas as gpd,pandas as pd,numpy as np,pathlib,os
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); r=gpd.read_file(root/'roads_az.gpkg',layer='roads',where="county_geoid='04005'"); r=r[r.MTFCC.str.startswith('S1') & r.MTFCC.ne('S1820')].copy().to_crs(26912); r['geomkey']=r.geometry.normalize().to_wkb(hex=True); cnt=r.geomkey.value_counts(); x=r[r.geomkey.isin(cnt[cnt>1].index)]
print('name uniqueness in dup groups',x.groupby('geomkey').FULLNAME.nunique(dropna=False).value_counts().to_dict())
print('RTTYP unique',x.groupby('geomkey').RTTYP.nunique(dropna=False).value_counts().to_dict())
print('examples different names')
for key,g in x.groupby('geomkey'):
 if g.FULLNAME.nunique(dropna=False)>1:
  print(g[['LINEARID','MTFCC','FULLNAME','RTTYP','state_code','county_geoid']].to_string(index=False))
  break
print('same name examples')
for key,g in x.groupby('geomkey'):
 if g.FULLNAME.nunique(dropna=False)==1:
  print(g[['LINEARID','MTFCC','FULLNAME','RTTYP']].to_string(index=False));break

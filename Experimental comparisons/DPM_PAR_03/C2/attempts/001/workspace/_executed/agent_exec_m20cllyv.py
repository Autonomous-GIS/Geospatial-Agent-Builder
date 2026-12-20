import os,pathlib,geopandas as gpd,pandas as pd,re
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(r/'acs_az.csv',dtype='string'); g=gpd.read_file(r/'tracts_az.gpkg'); a=a[a.county=='021']; g=g[g.COUNTYFP=='021']
m=a.merge(g[['GEOID','NAME','NAMELSAD','TRACTCE']],on='GEOID',validate='one_to_one',suffixes=('_acs','_geo'))
def tract_disp(code):
 s=str(code); return str(int(s[:4])) if s[4:]=='00' else f'{int(s[:4])}.{s[4:]}'
def parse(n):
 q=re.search(r'(?:Census Tract )?([0-9]+(?:\.[0-9]+)?)',str(n)); return q.group(1) if q else None
print('geo NAME mismatch vs code',sum(parse(n)!=tract_disp(c) for n,c in zip(m.NAME_geo,m.TRACTCE)))
print('geo LSAD mismatch',sum(parse(n)!=tract_disp(c) for n,c in zip(m.NAMELSAD,m.TRACTCE)))
print('acs label mismatch vs geo code',sum(re.search(r'Census Tract ([^;]+)',n).group(1)!=tract_disp(c) for n,c in zip(m.NAME_acs,m.TRACTCE)))
print(m[['GEOID','NAME_geo','NAMELSAD','TRACTCE']].head(3).to_string(index=False))
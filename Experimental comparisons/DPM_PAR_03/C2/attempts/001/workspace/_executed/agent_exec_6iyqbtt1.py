import os,pathlib,geopandas as gpd,pandas as pd,re
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(r/'acs_az.csv',dtype='string'); g=gpd.read_file(r/'tracts_az.gpkg'); a=a[a.county=='021']; g=g[g.COUNTYFP=='021']
m=a.merge(g[['GEOID','NAME','NAMELSAD','TRACTCE']],left_on='GEOID',right_on='GEOID',validate='one_to_one')
def tract_disp(code):
 s=str(code); return str(int(s[:4])) if s[4:]=='00' else f'{int(s[:4])}.{s[4:]}'
def parse(n):
 q=re.search(r'(?:Census Tract )?([0-9]+(?:\.[0-9]+)?)',str(n)); return q.group(1) if q else None
print('geo NAME mismatch vs code',sum(m.apply(lambda x: parse(x.NAME)!=tract_disp(x.TRACTCE),axis=1)))
print('geo LSAD mismatch',sum(m.apply(lambda x: parse(x.NAMELSAD)!=tract_disp(x.TRACTCE),axis=1)))
print('acs label vs geo code',sum(m.apply(lambda x: re.search(r'Census Tract ([^;]+)',x.NAME_x).group(1)!=tract_disp(x.TRACTCE),axis=1)))
print(m[['GEOID','NAME','NAMELSAD','TRACTCE']].head(3).to_string(index=False))
import geopandas as gpd,pandas as pd,os
D=os.environ['AGENT_DATA_DIR'];p=gpd.read_file(D+'/tracts_az.gpkg');a=pd.read_csv(D+'/acs_az.csv');a.GEOID=a.GEOID.astype(str).str.zfill(11);p=p[p.COUNTYFP=='021'].merge(a,on='GEOID').to_crs(32612); ids=['04021941402','04021941401','04021941300','04021001712','04021002106']; x=p[p.GEOID.isin(ids)].set_index('GEOID')
for i in ids:
 for j in ids:
  if i<j:
   inter=x.loc[i].geometry.boundary.intersection(x.loc[j].geometry.boundary).length
   if inter: print(i,j,'shared m',inter,'bounds',x.loc[i].geometry.bounds,x.loc[j].geometry.bounds)

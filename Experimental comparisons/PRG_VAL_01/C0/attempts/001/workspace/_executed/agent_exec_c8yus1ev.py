import os,pandas as pd,geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; c=pd.read_csv(os.path.join(D,'acs_pa.csv'),dtype={'GEOID':str});g=gpd.read_file(os.path.join(D,'tracts_pa.gpkg'))
print(g[['STATEFP','COUNTYFP','TRACTCE','GEOID','NAME','NAMELSAD','GEOIDFQ']].head(8).to_string(index=False))
print(c.tail(3)[['NAME','GEOID']].to_string(index=False));
print('county unique',g[['COUNTYFP']].drop_duplicates().shape, 'acscounty',c.county.nunique())
print('ACS names malformed',(~c.NAME.str.endswith('; Pennsylvania')).sum())
# compare ACS tract component to NAMELSAD after Census Tract text
label=c.NAME.str.split(';',expand=True)[0].str.replace('Census Tract ','',regex=False).str.strip()
lookup=g[['GEOID','NAMELSAD']].copy(); z=pd.DataFrame({'GEOID':c.GEOID,'label':label}).merge(lookup,on='GEOID'); print('label mismatch', (z.label!=z.NAMELSAD.str.replace('Census Tract ','',regex=False)).sum(), z[z.label!=z.NAMELSAD.str.replace('Census Tract ','',regex=False)].head())
# area sum/unary union EPSG appropriate equal area
p=g.to_crs('EPSG:5070'); print('sumarea',p.area.sum(),'union',p.geometry.union_all().area, 'relative overlap', (p.area.sum()-p.geometry.union_all().area)/p.area.sum())
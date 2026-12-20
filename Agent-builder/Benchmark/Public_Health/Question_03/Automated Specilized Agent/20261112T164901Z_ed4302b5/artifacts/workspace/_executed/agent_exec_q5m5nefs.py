import os,pandas as pd,geopandas as gpd, numpy as np
D=os.environ['AGENT_DATA_DIR']
s=pd.read_csv(os.path.join(D,'svi_nyc_tracts.csv'),dtype={'FIPS':str})
p=pd.read_csv(os.path.join(D,'places_nyc_tracts.csv'),dtype={'tractfips':str}); p=p[p.countyname.isin(['Bronx','Kings','Queens'])]
for county in ['36005','36047','36081']:
 fips=set(s.loc[s.STCNTY.astype(str)==county,'FIPS']); pf=set(p.loc[p.countyfips.astype(str)==county,'tractfips'])
 print(county,'SVI n',len(fips),'PLACES n',len(pf),'intersection',len(fips&pf),'svi-only',len(fips-pf),'places-only',len(pf-fips))
for b,f in [('Bronx','places_tracts_bronx.gpkg'),('Brooklyn','places_tracts_brooklyn.gpkg'),('Queens','places_tracts_queens.gpkg')]:
 g=gpd.read_file(os.path.join(D,f)); print(b,'n',len(g),'null asthma geoids',g.loc[g.casthma_crudeprev.isna(),'GEOID'].tolist(),'GEOID/FIPS mismatch',int((g.GEOID.astype(str)!=g.tractfips.astype(str)).sum()))

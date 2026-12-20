import os, geopandas as gpd, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']
for borough, f in [('Bronx','places_tracts_bronx.gpkg'),('Brooklyn','places_tracts_brooklyn.gpkg'),('Queens','places_tracts_queens.gpkg')]:
 g=gpd.read_file(os.path.join(D,f)); print('\n',borough,len(g)); print('unique GEOID',g.GEOID.nunique(),'geometry valid',g.geometry.is_valid.sum(),'empty',g.geometry.is_empty.sum())
 print('missing metrics',g.casthma_crudeprev.isna().sum(),'missing totalpop',g.totalpopulation.isna().sum(),'missing SVI',g.RPL_THEMES.isna().sum() if 'RPL_THEMES' in g else 'no')
 print('fields relevant',g[['GEOID','tractfips','casthma_crudeprev','totalpopulation','totalpop18plus','RPL_THEMES']].head(4).to_string(index=False))
 print('bounds',g.total_bounds)
 print('GEOID not PLACES',g.loc[g.casthma_crudeprev.isna(),'GEOID'].head(20).tolist())
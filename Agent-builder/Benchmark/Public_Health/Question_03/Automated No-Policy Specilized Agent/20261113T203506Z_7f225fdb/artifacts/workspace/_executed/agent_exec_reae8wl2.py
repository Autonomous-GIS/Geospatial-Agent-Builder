import pandas as pd, geopandas as gpd, os, numpy as np
D=os.environ['AGENT_DATA_DIR']; p=pd.read_csv(os.path.join(D,'places_nyc_tracts.csv'),dtype={'tractfips':str,'countyfips':str}); s=pd.read_csv(os.path.join(D,'svi_nyc_tracts.csv'),dtype={'FIPS':str,'STCNTY':str})
for b,f in [('Bronx','bronx'),('Brooklyn','brooklyn'),('Queens','queens')]:
 g=gpd.read_file(os.path.join(D,f'places_tracts_{f}.gpkg'))
 print('\n',b,'gpkg',len(g),'unique GEOID',g.GEOID.nunique(),'place populated',g.casthma_crudeprev.notna().sum(),'distinct key matches csv')
 c=p[p.countyname.isin(['Kings'] if b=='Brooklyn' else [b])].copy()
 print('csv',len(c),'unique',c.tractfips.nunique())
 gids=set(g.GEOID.astype(str)); keys=set(c.tractfips.astype(str)); print('GPKG not csv',len(gids-keys),sorted(gids-keys)[:8]); print('csv not gpkg',len(keys-gids),sorted(keys-gids)[:8]);
 print('gpkg no asthma geoid examples',g.loc[g.casthma_crudeprev.isna(),'GEOID'].head(8).tolist())
print('\nSVI sentinels'); print(s[['RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4']].apply(lambda x:(x==-999).sum()).to_dict()); print('nan',s.isna().sum().to_dict())

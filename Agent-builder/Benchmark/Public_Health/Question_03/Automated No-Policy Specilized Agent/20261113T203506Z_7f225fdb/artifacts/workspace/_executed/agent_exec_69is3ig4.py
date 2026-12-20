import os,pandas as pd,geopandas as gpd,numpy as np
D=os.environ['AGENT_DATA_DIR']
p=pd.read_csv(os.path.join(D,'places_nyc_tracts.csv'),dtype={'tractfips':str,'countyfips':str})
for bn,cf,fn in [('Bronx','36005','bronx'),('Brooklyn','36047','brooklyn'),('Queens','36081','queens')]:
 g=gpd.read_file(os.path.join(D,f'places_tracts_{fn}.gpkg'))
 a=p[p.countyfips==cf][['tractfips','casthma_crudeprev']].copy();a.tractfips=a.tractfips.str.zfill(11)
 gg=g[['GEOID','casthma_crudeprev']].copy(); gg.GEOID=gg.GEOID.astype(str)
 m=a.merge(gg,left_on='tractfips',right_on='GEOID',suffixes=('_csv','_gpkg'),validate='one_to_one')
 diff=(pd.to_numeric(m.casthma_crudeprev_csv)-pd.to_numeric(m.casthma_crudeprev_gpkg)).abs()
 print(bn,'matched',len(m),'max_abs_difference',diff.max(),'all_equal',bool((diff<1e-9).all()),'CI_nonnull',p.loc[p.countyfips==cf,'casthma_crude95ci'].notna().sum())

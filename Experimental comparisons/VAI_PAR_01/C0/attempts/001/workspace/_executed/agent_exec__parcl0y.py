import os,pandas as pd,geopandas as gpd
root=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(root,'acs_pa.csv'),dtype={'GEOID':str}); g=gpd.read_file(os.path.join(root,'tracts_pa.gpkg'), columns=['GEOID','STATEFP','COUNTYFP'])
sel=df[(df.state==42)&(df.county==27)]; gg=g[(g.STATEFP.astype(int)==42)&(g.COUNTYFP.astype(int)==27)]
print('table rows',len(sel),'geo rows',len(gg),'missing geos',set(sel.GEOID)-set(gg.GEOID),'extra geos',set(gg.GEOID)-set(sel.GEOID));
import numpy as np
s=sel[['total_population_est','poverty_universe_est','below_poverty_est']].sum(); print(s); print('rates',s.below_poverty_est/s.poverty_universe_est*100,s.below_poverty_est/s.total_population_est*100,'gap pp',(s.below_poverty_est/s.poverty_universe_est-s.below_poverty_est/s.total_population_est)*100)
print('tract total/pop universe below > universe?',(sel.below_poverty_est>sel.poverty_universe_est).sum(), 'zero?',(sel.poverty_universe_est==0).sum())
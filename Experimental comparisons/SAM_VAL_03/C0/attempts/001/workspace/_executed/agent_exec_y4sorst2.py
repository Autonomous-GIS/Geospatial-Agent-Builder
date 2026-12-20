# sensitivity test upper p exact and stats
import os,pandas as pd,geopandas as gpd,numpy as np
from libpysal.weights import Queen
from esda.moran import Moran
b=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(b+'/acs_pa.csv',dtype={'GEOID':str});g=gpd.read_file(b+'/tracts_pa.gpkg');x=d[d.county==27].merge(g[['GEOID','geometry']],on='GEOID');x['r']=x.below_poverty_est/x.poverty_universe_est;v=x[(x.poverty_universe_est>=100)&np.isfinite(x.r)].reset_index(drop=True);w=Queen.from_dataframe(v,use_index=False);np.random.seed(24681357);m=Moran(v.r.values,w,permutations=99999);print(m.I, np.mean(m.sim), np.std(m.sim),m.z_sim, (np.count_nonzero(m.sim>=m.I)+1)/(len(m.sim)+1),m.p_sim)
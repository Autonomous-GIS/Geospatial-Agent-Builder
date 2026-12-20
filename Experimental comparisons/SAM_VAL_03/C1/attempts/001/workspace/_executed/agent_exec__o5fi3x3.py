import os, pandas as pd, geopandas as gpd, numpy as np
from libpysal.weights import Queen
D=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(D,'acs_pa.csv'),dtype={'GEOID':str}); g=gpd.read_file(os.path.join(D,'tracts_pa.gpkg'),layer='tracts'); x=g[g.GEOID.str.startswith('42027')].merge(df,on='GEOID',suffixes=('_geo','_acs'),validate='one_to_one'); x['poverty_rate']=x.below_poverty_est/x.poverty_universe_est
print(x.shape, x[['GEOID','NAME_acs','poverty_universe_est','below_poverty_est','poverty_rate']].to_string(index=False)); print('null',x.poverty_rate.isna().sum(),'invalid geom',(~x.geometry.is_valid).sum(),'zero den',(x.poverty_universe_est<=0).sum()); w=Queen.from_dataframe(x,use_index=False); print('n',w.n,'islands',w.islands,'components',w.n_components,'neighbors min max',min(w.cardinalities.values()),max(w.cardinalities.values())); print('weights IDs sample',w.id_order[:5]); print('versions')
import esda,libpysal
print(esda.__version__,libpysal.__version__)
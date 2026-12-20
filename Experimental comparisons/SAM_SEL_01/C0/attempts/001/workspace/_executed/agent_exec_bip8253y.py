import geopandas as gpd,pandas as pd,os,warnings
from libpysal.weights import Queen
from scipy.sparse.csgraph import connected_components
G=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_wa.gpkg')); G['GEOID']=G.GEOID.astype(str);K=G[G.COUNTYFP=='033'].copy();A=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_wa.csv'),dtype={'GEOID':str});K=K.merge(A[['GEOID','poverty_universe_est']],on='GEOID');D=K[K.poverty_universe_est>0].copy().reset_index(drop=True)
with warnings.catch_warnings():
 warnings.simplefilter('ignore'); w=Queen.from_dataframe(D,ids='GEOID')
num, lab=connected_components(w.sparse, directed=False)
import numpy as np
print(num,sorted(np.bincount(lab),reverse=True))
with warnings.catch_warnings():
 warnings.simplefilter('ignore'); wf=Queen.from_dataframe(K,ids='GEOID')
print('excluded tract queen neighbors',wf.neighbors['53033990100'])
print('min/max Queen neighbor n',min(map(len,w.neighbors.values())),max(map(len,w.neighbors.values())))
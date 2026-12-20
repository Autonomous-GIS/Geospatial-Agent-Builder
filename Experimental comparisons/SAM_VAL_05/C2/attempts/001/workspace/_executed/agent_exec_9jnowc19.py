import os,sys,numpy as np,geopandas as gpd
sys.path.insert(0,os.environ['AGENT_WORKSPACE']); import analysis
from libpysal.weights import Queen
from esda import Moran
g=analysis.pixel_shares(os.environ['AGENT_DATA_DIR']); w=Queen.from_dataframe(g,ids=list(range(len(g)))); w.transform='R'; W=w.sparse.tocsr(); y=g.developed_share.to_numpy(); z=y-y.mean(); print('n,s0,den,num,I',len(y),W.sum(),z@z,z@(W@z),len(y)/W.sum()*(z@(W@z))); m=Moran(y,w,permutations=0); print(m.I, m.z2, m.s0, m.den); print(analysis.global_moran(y,w,99,1))

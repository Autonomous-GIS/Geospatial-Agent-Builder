import numpy as np, pandas as pd, os, geopandas as gpd, json, pathlib
# Tiny hand-checkable path graph to validate signs of the implementation formula.
A=np.array([[0,1,0,0],[1,0,1,0],[0,1,0,1],[0,0,1,0]],float); W=A/A.sum(axis=1,keepdims=True)
def moran(x):
 z=x-np.mean(x); return (len(x)/W.sum())*(z@W@z)/(z@z)
print('synthetic smooth I',moran(np.array([0.,1.,2.,3.])),'alternating I',moran(np.array([0.,1.,0.,1.])))
# Validate recorded result p formula / values and basic source joins
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=pd.read_csv(ws/'results.csv'); print('p formula valid',np.allclose(r.p_upper,(r.upper_tail_exceedances+1)/(r.permutations+1))); print('rows',len(r),'stats match esda',np.allclose(r.moran_I,r.esda_I_check,atol=1e-12)); print('outputs exist',[(n,(ws/n).is_file()) for n in ['results.csv','decision_note.md','analysis.py']])
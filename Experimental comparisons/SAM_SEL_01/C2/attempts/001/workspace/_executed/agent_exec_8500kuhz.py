import geopandas as gpd,pandas as pd,numpy as np,os,matplotlib.pyplot as plt
from pathlib import Path
from shapely.geometry import LineString
from libpysal.weights import Queen
from scipy.sparse.csgraph import connected_components
root=Path(os.environ['AGENT_DATA_DIR']);ws=Path(os.environ['AGENT_WORKSPACE']);g=gpd.read_file(root/'tracts_wa.gpkg');d=pd.read_csv(root/'acs_wa.csv',dtype={'GEOID':str});g['GEOID']=g.GEOID.astype(str).str.zfill(11)
k=g[(g.STATEFP.astype(str).str.zfill(2)=='53')&(g.COUNTYFP.astype(str).str.zfill(3)=='033')].copy().merge(d[['GEOID','poverty_universe_est','below_poverty_est']],on='GEOID',how='left');k['rate']=100*k.below_poverty_est/k.poverty_universe_est;k=k[np.isfinite(k.rate)].sort_values('GEOID').reset_index(drop=True)
w=Queen.from_dataframe(k,ids='GEOID'); comps,lab=connected_components(w.sparse,directed=False); print('components sizes',pd.Series(lab).value_counts().to_dict())
# projected map with centroid-joining graph lines; unique undirected links
kp=k.to_crs(2285); idx={id:i for i,id in enumerate(k.GEOID)}
lines=[]
for i,(u,ns) in enumerate(w.neighbors.items()):
 for v in ns:
  if u<v:
   a=kp.geometry.iloc[idx[u]].representative_point(); b=kp.geometry.iloc[idx[v]].representative_point();lines.append(LineString([a,b]))
import geopandas as gpd
edges=gpd.GeoDataFrame(geometry=lines,crs=kp.crs)
fig,ax=plt.subplots(figsize=(8,9)); kp.boundary.plot(ax=ax,color='#777777',linewidth=.25);edges.plot(ax=ax,color='#1769aa',linewidth=.35,alpha=.45)
kp.loc[lab==1].boundary.plot(ax=ax,color='red',linewidth=1.1)
ax.set_title('King County tract Queen-neighbor graph\nBlue: representative-point links; red: disconnected 2-tract component');ax.set_axis_off();fig.tight_layout();path=ws/'_queen_graph_check.png';fig.savefig(path,dpi=130);plt.close(fig);print(path)

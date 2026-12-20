import os, geopandas as gpd, numpy as np
from sklearn.neighbors import BallTree
D=os.environ['AGENT_DATA_DIR']; e=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg'))
co=np.radians(e[['latitude','longitude']].to_numpy()); tree=BallTree(co,metric='haversine'); dd,ii=tree.query(co,k=2); nn=dd[:,1]*6371.0088
print(np.quantile(nn,[0,.1,.25,.5,.75,.9,.95,1]).round(1).tolist())
# nearest pair count within 10,25,50 km
for t in [10,25,50,100]: print(t,(nn<t).sum())
# per-state number, coordinate spread median nearest within-state via BallTree
for st,pre in [('NJ','34'),('NY','36'),('PA','42')]:
 x=e[e.site_id.str.startswith(pre)]; co=np.radians(x[['latitude','longitude']].to_numpy()); dt,_=BallTree(co,metric='haversine').query(co,k=2); a=dt[:,1]*6371.0088
 print(st,len(x),'NN median/range',round(np.median(a),1),round(a.min(),1),round(a.max(),1))
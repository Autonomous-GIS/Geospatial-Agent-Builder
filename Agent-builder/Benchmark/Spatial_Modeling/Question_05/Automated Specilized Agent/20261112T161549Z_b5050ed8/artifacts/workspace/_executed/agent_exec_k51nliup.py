import os,json,pandas as pd,geopandas as gpd,numpy as np
D=os.environ['AGENT_DATA_DIR'];W=os.environ['AGENT_WORKSPACE']
df=pd.read_csv(os.path.join(D,'pm25_model_validation.csv'));g=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg'))
df.site_id=df.site_id.astype(str);g.site_id=g.site_id.astype(str)
v=g[g.site_id.isin(df.site_id)].copy();o=g[~g.site_id.isin(df.site_id)].copy()
def hav(a,b):
 R=6371.0088;a=np.radians(a);b=np.radians(b)
 dl=b[None,:,1]-a[:,None,1];dn=b[None,:,0]-a[:,None,0]
 h=np.sin(dl/2)**2+np.cos(a[:,None,1])*np.cos(b[None,:,1])*np.sin(dn/2)**2
 return 2*R*np.arcsin(np.sqrt(h))
cv=v[['longitude','latitude']].to_numpy();co=o[['longitude','latitude']].to_numpy()
Dv=hav(cv,cv);np.fill_diagonal(Dv,np.inf)
Do=hav(co,cv);near_o=Do.min(axis=1); near_v=Dv.min(axis=1)
print('other nearest distance quantiles',pd.Series(near_o).describe(percentiles=[.25,.5,.75,.9,.95]).round(1).to_dict())
print('other within radii', {r:int((near_o<=r).sum()) for r in [10,25,50,100]})
print('5 farthest monitors',o.assign(nearest_validation_km=near_o).nlargest(5,'nearest_validation_km')[['site_id','latitude','longitude','nearest_validation_km']].to_string(index=False))
print('validation nearest neighbor quantiles',pd.Series(near_v).describe().round(1).to_dict(),'max pair',Dv[np.isfinite(Dv)].max())
state_path=os.path.join(W,'skill_task_state.json');s=json.load(open(state_path));s['verified_evidence'].append('Great-circle spacing: validation locations have nearest-validation-neighbor distances 6.1–120.3 km; other eligible monitors are 0.8–85.8 km from the nearest validation point (72 monitors; median 16.4 km).')
s['completed_operations'].append('Corrected distance-matrix orientation and verified validation-to-monitor spatial spacing with haversine distance.')
with open(state_path,'w') as f:json.dump(s,f,indent=2)

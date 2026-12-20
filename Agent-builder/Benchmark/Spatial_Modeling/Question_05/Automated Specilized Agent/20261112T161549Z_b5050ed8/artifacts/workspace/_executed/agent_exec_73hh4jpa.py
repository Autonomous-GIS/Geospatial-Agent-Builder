import os, pandas as pd, geopandas as gpd, numpy as np
from scipy.spatial.distance import cdist
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
df=pd.read_csv(os.path.join(D,'pm25_model_validation.csv')); g=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg'))
df['site_id']=df.site_id.astype(str); g['site_id']=g.site_id.astype(str)
v=g[g.site_id.isin(df.site_id)].copy(); other=g[~g.site_id.isin(df.site_id)].copy()
# haversine km
R=6371.0088
def hav(lonlat1,lonlat2):
 a=np.radians(lonlat1); b=np.radians(lonlat2)
 dlat=b[:,None,1]-a[None,:,1]; dlon=b[:,None,0]-a[None,:,0]
 x=np.sin(dlat/2)**2+np.cos(a[None,:,1])*np.cos(b[:,None,1])*np.sin(dlon/2)**2
 return 2*R*np.arcsin(np.sqrt(x))
coords=lambda x: x[['longitude','latitude']].to_numpy()
# validation nearest pair dist
Dvv=hav(coords(v),coords(v)); np.fill_diagonal(Dvv,np.inf)
nearest_val=Dvv.min(axis=1)
Dov=hav(coords(v),coords(other))
nearest_other_to_validation=Dov.min(axis=0)
# counts per state and bounds
state=lambda ids: ids.str[:2].map({'36':'NY','42':'PA','34':'NJ'}).fillna('Other')
print('counts per state all',state(g.site_id).value_counts().to_dict(),'validation',state(v.site_id).value_counts().to_dict(),'other',state(other.site_id).value_counts().to_dict())
print('valid bbox [lonmin,latmin,lonmax,latmax]',v.total_bounds.tolist())
print('other sites nearest validation km quantiles',pd.Series(nearest_other_to_validation).describe(percentiles=[.25,.5,.75,.9,.95]).round(1).to_dict())
print('all validation nearest validation neighbor km quantiles',pd.Series(nearest_val).describe().round(1).to_dict())
print('max val pair distance km',Dvv[np.isfinite(Dvv)].max())
print('non-validation monitor count within 10/25/50/100 km of validation site', {r:int((nearest_other_to_validation<=r).sum()) for r in [10,25,50,100]})
print('non-validation farthest and nearest summary',other.assign(nearest_val_km=nearest_other_to_validation).nlargest(5,'nearest_val_km')[['site_id','latitude','longitude','nearest_val_km']].to_string(index=False))
# save updated state
p=os.path.join(W,'skill_task_state.json')
import json
s=json.load(open(p));s['verified_evidence']=["All 15 CSV site IDs match the 87-point GeoPackage; all 15 observed values exactly equal the GeoPackage pm25_ug_m3 values.","Monitor coordinates are in EPSG:4326 and span three state FIPS prefixes (NY, PA, NJ); validation subset is 15 of 87 locations." ]
s['completed_operations']=["Computed n=15 pointwise bias, MAE, RMSE and correlation from supplied table.","Joined validation rows to monitor points by site_id; verified exact observed-value match.","Summarized spatial distribution and nearest-site distances using haversine distances."]
s['unresolved_assumptions']=["Prediction period and spatial support are not explicitly stated in the CSV.","No model/training-data provenance, split design, fold assignment, prediction-generation code, uncertainty, or independent third-party verification supplied.","Exact observation overlap with the monitor file establishes shared records, not whether those observations were excluded from model fitting.","Locations are clustered and unevenly sampled; transfer target (near-site interpolation versus new regions) is not specified."]
s['completed_status']='Descriptive assessment complete; independent validation and geographic transfer remain unverified.'
with open(p,'w') as f:json.dump(s,f,indent=2)
print('state updated',p)
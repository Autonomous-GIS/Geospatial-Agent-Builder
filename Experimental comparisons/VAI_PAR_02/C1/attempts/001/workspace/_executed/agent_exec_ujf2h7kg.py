import os
import numpy as np, pandas as pd, geopandas as gpd
from scipy.spatial import cKDTree
from pyproj import Transformer

inp=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
os.makedirs(out, exist_ok=True)
h=pd.read_csv(os.path.join(inp,'hospitals.csv'))
t=gpd.read_file(os.path.join(inp,'tracts_fl.gpkg'))
# Select 2020-era Census tract layer records for Miami-Dade County using state/county FIPS.
tracts=t.loc[(t['STATEFP'].astype(str).str.zfill(2)=='12') & (t['COUNTYFP'].astype(str).str.zfill(3)=='086')].copy()
hosp=h.loc[(h['state']=='FL') & (h['county']=='Miami-Dade')].copy()
# Representative origin: Census internal point supplied on each tract row.
tracts['INTPTLAT']=pd.to_numeric(tracts.INTPTLAT, errors='coerce')
tracts['INTPTLON']=pd.to_numeric(tracts.INTPTLON, errors='coerce')
assert len(tracts)==707 and tracts.GEOID.is_unique
assert len(hosp)==38 and hosp.hospital_id.is_unique
assert not tracts[['INTPTLAT','INTPTLON']].isna().any().any()
assert not hosp[['latitude','longitude']].isna().any().any()
# Local projected CRS, metres: UTM zone 17N, appropriate for Miami-Dade.
transform=Transformer.from_crs('EPSG:4326','EPSG:32617',always_xy=True)
ox,oy=transform.transform(tracts.INTPTLON.to_numpy(),tracts.INTPTLAT.to_numpy())
hx,hy=transform.transform(hosp.longitude.to_numpy(),hosp.latitude.to_numpy())
orig=np.column_stack([ox,oy]); hxy=np.column_stack([hx,hy])
scenarios={
 'all_recorded': hosp,
 'open_any_type': hosp.loc[hosp.status.eq('OPEN')],
 'open_general_acute': hosp.loc[hosp.status.eq('OPEN') & hosp.type.eq('GENERAL ACUTE CARE')],
 'open_acute_plus_children_military': hosp.loc[hosp.status.eq('OPEN') & hosp.type.isin(['GENERAL ACUTE CARE','CHILDREN','MILITARY'])],
}
base=tracts[['GEOID','NAME','NAMELSAD','ALAND','AWATER','INTPTLAT','INTPTLON']].copy()
base=base.rename(columns={'INTPTLAT':'tract_internal_point_lat','INTPTLON':'tract_internal_point_lon'})
summary=[]
for label, facilities in scenarios.items():
    inds=hosp.index.get_indexer(facilities.index)
    tree=cKDTree(hxy[inds])
    d, ii=tree.query(orig,k=1)
    nearest=facilities.iloc[ii].reset_index(drop=True)
    base[f'{label}_nearest_distance_m']=np.round(d,1)
    base[f'{label}_nearest_hospital_id']=nearest.hospital_id.to_numpy()
    base[f'{label}_nearest_hospital_name']=nearest.name.to_numpy()
    dist=pd.Series(d)
    summary.append({'scenario':label,'eligible_facilities':len(facilities),'minimum_km':d.min()/1000,
                    'median_km':np.median(d)/1000,'mean_km':d.mean()/1000,
                    'p90_km':np.percentile(d,90)/1000,'maximum_km':d.max()/1000,
                    'median_delta_vs_all_recorded_km':np.median(d)/1000-np.median(cKDTree(hxy).query(orig)[0])/1000})
# stable GEOID order in output
base=base.sort_values('GEOID').reset_index(drop=True)
csvpath=os.path.join(out,'miami_facility_sensitivity.csv')
base.to_csv(csvpath,index=False)
# Recompute robust summary and changes in nearest distances relative to all records
summary_df=pd.DataFrame(summary)
print('OUTPUT',csvpath,'rows',len(base),'columns',len(base.columns))
print(summary_df.to_string(index=False,float_format=lambda x:f'{x:.3f}'))
for label in list(scenarios)[1:]:
    delta=base[f'{label}_nearest_distance_m']-base['all_recorded_nearest_distance_m']
    print(label, 'tracts distance increased',int((delta>0.05).sum()),'of',len(delta),'max increase km',round(delta.max()/1000,3),'median increase km',round(delta.median()/1000,3))

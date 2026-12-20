import os, pandas as pd, geopandas as gpd, numpy as np, json
from pyproj import Transformer
from scipy.spatial import cKDTree
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
t=gpd.read_file(D+'/tracts_pa.gpkg')
h=pd.read_csv(D+'/hospitals.csv')
# County geographies are identified by Census GEOID.
ct=t[t.GEOID.astype(str).str.zfill(11).str.startswith('42027')].copy()
ct['GEOID']=ct.GEOID.astype(str).str.zfill(11)
# Census representative interior points; transform lon/lat to a common metric CRS.
tr=Transformer.from_crs('EPSG:4326','EPSG:5070',always_xy=True)
xs,ys=tr.transform(ct.INTPTLON.astype(float).to_numpy(),ct.INTPTLAT.astype(float).to_numpy())
tract_xy=np.column_stack([xs,ys])
h['county_fips']=pd.to_numeric(h.county_fips,errors='coerce').astype('Int64')
h['latitude']=pd.to_numeric(h.latitude,errors='coerce');h['longitude']=pd.to_numeric(h.longitude,errors='coerce')
h['status']=h.status.astype(str).str.strip().str.upper();h['type']=h.type.astype(str).str.strip().str.upper()
# Coordinates all complete in inventory; retain only currently OPEN records for access metrics.
open_h=h[(h.status=='OPEN')&h.latitude.notna()&h.longitude.notna()].copy()

def project_rows(df):
    x,y=tr.transform(df.longitude.to_numpy(),df.latitude.to_numpy())
    return np.column_stack([x,y])
acute=open_h[open_h.type.eq('GENERAL ACUTE CARE')].copy()
acute_xy=project_rows(acute)
acute_tree=cKDTree(acute_xy)
d_m, idx=acute_tree.query(tract_xy,k=1)
mi_per_m=1/1609.344
# Within-radius counts of open acute-care sites in supplied nationwide inventory.
counts10=np.array([len(x) for x in acute_tree.query_ball_point(tract_xy,10*1609.344)])
counts25=np.array([len(x) for x in acute_tree.query_ball_point(tract_xy,25*1609.344)])
nearest=acute.iloc[idx].reset_index(drop=True)
# Secondary comparison: closest open record of any facility type in inventory.
all_xy=project_rows(open_h)
all_tree=cKDTree(all_xy)
all_dm,all_idx=all_tree.query(tract_xy,k=1)
all_near=open_h.iloc[all_idx].reset_index(drop=True)
out=pd.DataFrame({
 'tract_geoid':ct.GEOID.to_numpy(),
 'tract_name':ct.NAMELSAD.astype(str).to_numpy(),
 'tract_internal_point_lat':ct.INTPTLAT.astype(float).to_numpy(),
 'tract_internal_point_lon':ct.INTPTLON.astype(float).to_numpy(),
 'nearest_open_general_acute_hospital_id':nearest.hospital_id.to_numpy(),
 'nearest_open_general_acute_hospital_name':nearest.name.astype(str).to_numpy(),
 'nearest_open_general_acute_hospital_county':nearest.county.astype(str).to_numpy(),
 'nearest_open_general_acute_hospital_state':nearest.state.astype(str).to_numpy(),
 'nearest_open_general_acute_distance_mi':np.round(d_m*mi_per_m,2),
 'open_general_acute_hospitals_within_10mi':counts10,
 'open_general_acute_hospitals_within_25mi':counts25,
 'nearest_open_inventory_facility_id':all_near.hospital_id.to_numpy(),
 'nearest_open_inventory_facility_type':all_near.type.to_numpy(),
 'nearest_open_inventory_facility_distance_mi':np.round(all_dm*mi_per_m,2),
}).sort_values('tract_geoid')
out.to_csv(W+'/tract_proximity.csv',index=False)
# County inventory context: county-of-location, not facilities serving the county.
county_all=h[h.county_fips.eq(42027)].copy()
county_open=county_all[county_all.status.eq('OPEN')]
county_closed=county_all[county_all.status.eq('CLOSED')]
ctxt=pd.DataFrame([{
 'county_name':'Centre','state':'PA','county_fips':'42027',
 'inventory_records_in_county':len(county_all),
 'open_inventory_facilities_in_county':len(county_open),
 'closed_inventory_facilities_in_county':len(county_closed),
 'open_general_acute_hospitals_in_county':int((county_open.type=='GENERAL ACUTE CARE').sum()),
 'open_nonacute_facilities_in_county':int((county_open.type!='GENERAL ACUTE CARE').sum()),
 'open_facility_counts_by_type_json':json.dumps(county_open.type.value_counts().sort_index().to_dict(),sort_keys=True),
 'open_facilities_county_fips_basis':'42027'
}])
ctxt.to_csv(W+'/county_context.csv',index=False)
print('tract count',len(out),'county context',ctxt.to_dict(orient='records'))
print('distance summary mi',out.nearest_open_general_acute_distance_mi.describe().round(2).to_dict())
print('counts 10/25 distribution',out.open_general_acute_hospitals_within_10mi.value_counts().sort_index().to_dict(),out.open_general_acute_hospitals_within_25mi.value_counts().sort_index().to_dict())
print('nearest type counts',out.nearest_open_inventory_facility_type.value_counts().to_dict())
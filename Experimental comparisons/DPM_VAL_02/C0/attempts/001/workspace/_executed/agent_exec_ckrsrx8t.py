import geopandas as gpd, pandas as pd, os, numpy as np, json
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']);
h=pd.read_csv(D/'hospitals.csv', dtype={'county_fips':'string'})
tx=h[h.state.eq('TX')].copy()
# Standardize source FIPS text without losing leading zeros
cf=tx['county_fips'].astype('string').str.replace(r'\.0$','',regex=True).str.strip().str.zfill(5)
tx['county_fips']=cf
county=gpd.read_file(D/'counties.geojson')
county=county[county['STATEFP'].astype(str).str.zfill(2)=='48'][['GEOID','NAME','geometry']].copy()
points=gpd.GeoDataFrame(tx, geometry=gpd.points_from_xy(pd.to_numeric(tx.longitude),pd.to_numeric(tx.latitude)),crs='EPSG:4326')
joined=gpd.sjoin(points,county,how='left',predicate='within').rename(columns={'GEOID':'mapped_county_fips','NAME':'mapped_county'})
assert len(joined)==len(tx) and joined.mapped_county.notna().all()
joined['recorded_county_fips']=joined['county_fips']
joined['county_name_match']=joined['county'].str.strip().str.casefold().eq(joined['mapped_county'].str.strip().str.casefold())
joined['county_fips_match']=joined['recorded_county_fips'].eq(joined['mapped_county_fips'])
joined['audit_status']='MATCH'
joined.loc[~joined.county_name_match & ~joined.county_fips_match,'audit_status']='NAME_AND_FIPS_MISMATCH'
joined.loc[~joined.county_name_match & joined.county_fips_match,'audit_status']='NAME_MISMATCH'
joined.loc[joined.county_name_match & ~joined.county_fips_match,'audit_status']='FIPS_MISMATCH'
joined['discrepancy']=(joined.audit_status!='MATCH')
# CSV uses standardized strings, no geometry/index. Keep source attributes plus explicit audit values.
csv_cols=list(h.columns)+['recorded_county_fips','mapped_county','mapped_county_fips','county_name_match','county_fips_match','audit_status','discrepancy']
out=joined[csv_cols].copy()
out.to_csv(W/'tx_hospital_county_audit.csv',index=False)
# Exceptions GPKG: only rows where recorded name or FIPS disagrees with polygon at provided coordinate.
exc=joined[joined.discrepancy].copy()
exc['discrepancy_reason']=exc.audit_status.map({'FIPS_MISMATCH':'Recorded county name agrees; recorded FIPS differs from mapped FIPS.','NAME_MISMATCH':'Recorded FIPS agrees; recorded county name differs from mapped county.','NAME_AND_FIPS_MISMATCH':'Both recorded county name and FIPS differ from mapped assignment.'})
# Exclude sjoin helper index column; keep geometry and source/audit fields.
exc=exc.drop(columns=['index_right'],errors='ignore')
exc.to_file(W/'tx_hospital_exceptions.gpkg',layer='hospital_county_exceptions',driver='GPKG')
print('csv', (W/'tx_hospital_county_audit.csv').stat().st_size, 'gpkg', (W/'tx_hospital_exceptions.gpkg').stat().st_size, 'rows',len(out),len(exc)); print(out.audit_status.value_counts().to_dict())
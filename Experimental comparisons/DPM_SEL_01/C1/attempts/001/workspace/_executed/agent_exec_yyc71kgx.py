import geopandas as gpd, os, pandas as pd, sqlite3
out=os.environ['AGENT_WORKSPACE']; gp=os.path.join(out,'az_hospitals.gpkg')
h=gpd.read_file(gp,layer='hospitals'); c=gpd.read_file(gp,layer='county_summary')
print('hospital',len(h),h.crs,h.geom_type.value_counts().to_dict(),h.geometry.isna().sum(),h.total_bounds)
print('county',len(c),c.crs,c.geom_type.value_counts().to_dict(),c['hospital_count'].sum(),c['known_beds_sum'].sum())
print('fields h',h.columns.tolist());print('fields c',c.columns.tolist())
print('ids unique',h.hospital_id.is_unique,'geoid unique county',c.GEOID.is_unique,'sum status',h.status.value_counts().to_dict())
print(pd.read_csv(os.path.join(out,'import_checks.csv')).to_string(index=False))
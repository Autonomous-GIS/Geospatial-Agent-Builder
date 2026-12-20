from pathlib import Path
import os, geopandas as gpd, pandas as pd
W=Path(os.environ['AGENT_WORKSPACE'])
# Read back generated outputs and verify structure and counts.
csv=pd.read_csv(W/'tx_hospital_county_audit.csv',dtype={'county_fips':'string','recorded_county_fips':'string','mapped_county_fips':'string'})
gpkg=gpd.read_file(W/'tx_hospital_exceptions.gpkg',layer='hospital_county_exceptions')
print(len(csv), csv.audit_status.value_counts().to_dict(),len(gpkg),gpkg.crs, gpkg.geometry.geom_type.value_counts().to_dict())

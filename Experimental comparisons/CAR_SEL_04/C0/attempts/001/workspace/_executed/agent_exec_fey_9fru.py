import pandas as pd,os
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv'); x=h[(h.state=='PA')&(h.county_fips.astype(str).str.zfill(5)=='42027')]; print(x.to_string(index=False));
import geopandas as gpd
r=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_pa.gpkg',where="county_geoid='42027'");
print('unique geometry types',r.geom_type.value_counts().to_dict()); print('null geom',r.geometry.isna().sum()); print('bbox',r.total_bounds)

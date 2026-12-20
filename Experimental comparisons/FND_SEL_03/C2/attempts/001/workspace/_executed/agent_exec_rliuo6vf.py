import os, pathlib, json, platform
import pandas as pd, geopandas as gpd, shapely
from shapely.ops import unary_union
b=pathlib.Path(os.environ['AGENT_DATA_DIR']); w=pathlib.Path(os.environ['AGENT_WORKSPACE']); w.mkdir(exist_ok=True,parents=True)
print('versions',gpd.__version__,shapely.__version__,pd.__version__)
# Read sources preserving IDs as strings
tracts=gpd.read_file(b/'tracts_pa.gpkg')
acs=pd.read_csv(b/'acs_pa.csv',dtype={'GEOID':'string'})
counties=gpd.read_file(b/'counties.geojson',dtype={'GEOID':'string'})
hosp=pd.read_csv(b/'hospitals.csv',dtype={'hospital_id':'string','county_fips':'string'})
print('tract crs',tracts.crs,'tracts',len(tracts),'acs',len(acs),'hosp',len(hosp),'county crs',counties.crs)
print('invalid tracts',int((~tracts.geometry.is_valid).sum()),'null',int(tracts.geometry.isna().sum()),'empty',int(tracts.geometry.is_empty.sum()))
print('ids unique',tracts.GEOID.nunique(),acs.GEOID.nunique(),'pop null/negative',acs.total_population_est.isna().sum(),(acs.total_population_est<0).sum())
print('hospital IDs unique',hosp.hospital_id.nunique(),'missing status',hosp.status.isna().sum(),'bad coord',(~hosp.latitude.between(-90,90)|~hosp.longitude.between(-180,180)|hosp.latitude.isna()|hosp.longitude.isna()).sum())

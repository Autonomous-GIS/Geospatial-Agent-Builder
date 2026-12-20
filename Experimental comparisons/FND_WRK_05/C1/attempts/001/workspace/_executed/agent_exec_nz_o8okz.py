import geopandas as gpd,pandas as pd,os
from shapely.geometry import Point
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); row=h[h.hospital_id.eq(7885739)].iloc[0]
c=gpd.read_file(D+'/counties.geojson'); pt=Point(row.longitude,row.latitude)
print(row[['name','county','county_fips','status','type']].to_dict())
print(c[c.geometry.covers(pt)][['GEOID','NAME']].to_string(index=False))
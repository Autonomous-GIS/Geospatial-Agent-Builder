import os,pandas as pd,geopandas as gpd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(p/'counties.geojson')
print('pa county rows',len(c[c.STATEFP=='42']))
print('Centre geometry',c[c.GEOID=='42027'].geometry.area.values)
h=pd.read_csv(p/'hospitals.csv'); pa=h[(h.state=='PA')&(h.status=='OPEN')]
print('PA open FIPS inconsistencies count', (pa.county_fips.astype('Int64').astype(str).str.zfill(5).str[:2]!='42').sum())
# county geometries contains point
centreg=c[c.GEOID=='42027'].to_crs(4326).geometry.iloc[0]
print('county field sites all inside polygon?',[(int(r.hospital_id),centreg.covers(__import__('shapely').geometry.Point(r.longitude,r.latitude))) for r in pa[pa.county_fips==42027].itertuples()])

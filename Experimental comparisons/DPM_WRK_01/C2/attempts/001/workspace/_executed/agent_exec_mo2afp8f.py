import json,os,hashlib,sys,pandas as pd,geopandas as gpd
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE']);
for f in ['hospitals.csv','county_population.csv','counties.geojson']:
 x=r/f; print(f,x.stat().st_size,hashlib.sha256(x.read_bytes()).hexdigest())
obj=json.loads((r/'counties.geojson').read_text()); print('geo crs raw',obj.get('crs'))
print('versions',pd.__version__,gpd.__version__)
c=pd.read_csv(w/'tx_county_services.csv',dtype={'GEOID':str}); gg=gpd.read_file(w/'tx_county_services.gpkg',layer='tx_county_services');
left=c.copy(); right=pd.DataFrame(gg.drop(columns='geometry'))
print('same columns/order',list(left.columns)==list(right.columns),'rows',len(right))
# non-geometry null/content comparison with normalized strings
print('source urls equal',left.hospital_source_urls.fillna('').equals(right.hospital_source_urls.fillna('')))

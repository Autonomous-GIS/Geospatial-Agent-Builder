import os, geopandas as gpd, pandas as pd
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
for f in ['pm25_2024_eligible_monitors.gpkg','pm25_screen_grid.gpkg']:
 print('\n',f)
 layers=gpd.list_layers(base/f)
 print(layers.to_string(index=False))
 for layer in layers.name:
  d=gpd.read_file(base/f,layer=layer)
  print(layer,'n',len(d),'crs',d.crs,'geom',d.geom_type.value_counts().to_dict(),'cols',list(d.columns))
  print(d.drop(columns='geometry').head(3).to_dict('records'))
rows=pd.read_csv(base/'epa_pm25_2024_panjny_candidate_rows.csv')
print('\ncandidate summary')
print('rows',len(rows),'state',rows['State Name'].value_counts().to_dict(),'parameter',rows['Parameter Code'].value_counts().to_dict(),'year',rows.Year.value_counts().to_dict(),'dur',rows['Sample Duration'].value_counts().to_dict(),'units',rows['Units of Measure'].value_counts().to_dict(),'metric',rows['Metric Used'].value_counts().to_dict(),'standard',rows['Pollutant Standard'].value_counts().to_dict(),'complete',rows['Completeness Indicator'].value_counts(dropna=False).to_dict())
print('unique site key',rows.site_key.nunique(),'sites by state',rows.drop_duplicates('site_key')['State Name'].value_counts().to_dict())
print(rows.groupby('State Name').agg(rows=('site_key','size'),sites=('site_key','nunique'),validday=('Valid Day Count','median'),obspercent=('Observation Percent','median'),mean=('Arithmetic Mean','mean'),minlat=('Latitude','min'),maxlat=('Latitude','max'),minlon=('Longitude','min'),maxlon=('Longitude','max')).to_string())
print('unique site data dup variation', rows.groupby('site_key').agg(n=('site_key','size'),means=('Arithmetic Mean','nunique'),sites=('Local Site Name','nunique'),obs=('Observation Count','nunique'),qual=('Completeness Indicator','nunique')).query('n>1').head(15).to_string())

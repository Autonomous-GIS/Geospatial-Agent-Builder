import os,pathlib,pandas as pd, geopandas as gpd, numpy as np
r=pathlib.Path(os.environ['AGENT_DATA_DIR'])
h=pd.read_csv(r/'hospitals.csv')
g=gpd.read_file(r/'tracts_wa.gpkg')
king=g[(g.STATEFP=='53')&(g.COUNTYFP=='033')]
print('tracts King',len(king),'unique GEOID',king.GEOID.nunique(),'invalid geom',(~king.geometry.is_valid).sum(),'empty',king.geometry.is_empty.sum())
print('hospital states',h.state.nunique(),'statuses',h.status.value_counts(dropna=False).to_dict(),'OPEN',sum(h.status.str.strip().str.upper()=='OPEN'))
openh=h[h.status.str.strip().str.upper()=='OPEN']
print('OPEN coordinate null',openh[['latitude','longitude']].isna().any(axis=1).sum(),'range lat',openh.latitude.min(),openh.latitude.max(),'lon',openh.longitude.min(),openh.longitude.max(),'duplicate IDs',openh.hospital_id.duplicated().sum())
print('King counties geoid sample',king[['STATEFP','COUNTYFP','GEOID','INTPTLAT','INTPTLON']].head().to_dict('records'))
print('King features has dup geoid',king.GEOID.duplicated().sum())
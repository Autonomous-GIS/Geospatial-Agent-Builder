import os, geopandas as gpd, pandas as pd
w=os.environ['AGENT_WORKSPACE']
p=os.path.join(w,'facilities.gpkg')
print(gpd.list_layers(p))
g=gpd.read_file(p,layer='open_records'); c=gpd.read_file(p,layer='king_county')
print('records',len(g),'crs',g.crs,'unique IDs',g.hospital_id.nunique(),'geom',g.geometry.geom_type.value_counts().to_dict(),'county boundary',len(c),c.crs)
print('audit',pd.read_csv(os.path.join(w,'audit.csv')).shape)
note=open(os.path.join(w,'decision_note.md')).read(); print('words',len(note.split())); print(note)

import pandas as pd, os, geopandas as gpd, json
b=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(b+'/hospitals.csv');
print('states',h.state.value_counts().head(12).to_dict(),'status',h.status.value_counts(dropna=False).to_dict())
wa=h[h.state=='WA']; print('WA',len(wa),'counties',wa.county.value_counts().head(12).to_dict(),'status',wa.status.value_counts(dropna=False).to_dict()); print('beds null',wa.beds.isna().sum(),'bed stats',wa.beds.describe().to_dict()); print('types',wa.type.value_counts().head(15).to_dict())
print('King rows',len(wa[wa.county.str.upper()=='KING'])); print(wa[wa.county.str.upper()=='KING'][['name','county','latitude','longitude','beds','type','status']].head(12).to_string(index=False))
# counties geojson schema
c=gpd.read_file(b+'/counties.geojson'); print('county', c.shape,c.crs,c.columns.tolist()); print(c.head(2).drop(columns='geometry').to_string(index=False))
import os,geopandas as gpd,pandas as pd
D=os.environ['AGENT_DATA_DIR']
for f in ['roads_wa.gpkg']:
 x=gpd.read_file(os.path.join(D,f)); print(x.shape,x.crs,x.columns.tolist(),x.geom_type.value_counts().to_dict()); print(x.drop(columns='geometry').head(10).to_string(index=False)); print('bounds',x.total_bounds)
ct=gpd.read_file(os.path.join(D,'counties.geojson')); print('counties',ct.shape,ct.crs,ct.columns.tolist());print(ct.drop(columns='geometry').head().to_string(index=False))
h=pd.read_csv(os.path.join(D,'hospitals.csv')); w=h[h.state.eq('WA')]; print('WA records',len(w),w.status.value_counts(dropna=False).to_dict());print(w[w.county.str.contains('King|Pierce',case=False,na=False)].to_string(index=False))
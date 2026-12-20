import os,pathlib,geopandas as gpd,pandas as pd,shapely,json,csv,struct
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
c=gpd.read_file(D/'counties.geojson',where="GEOID='42027'"); r=gpd.read_file(D/'roads_pa.gpkg',layer='roads',where="county_geoid='42027'")
selected=r[r.MTFCC.isin(['S1100','S1200','S1400'])].copy(); cg=c.geometry.iloc[0]
selected['geometry']=selected.geometry.intersection(cg)
print('by cat pre/post clip rows:')
for cat,codes in [('major',['S1100','S1200']),('local',['S1400'])]:
 q=selected[selected.MTFCC.isin(codes)]
 print(cat,'pre expected',int(r.MTFCC.isin(codes).sum()),'post rows',len(q),'null',q.geometry.isna().sum(),'empty',q.geometry.is_empty.sum(),'geom types',q.geom_type.value_counts().to_dict(),'invalid',(~q.geometry.is_valid).sum(),'bounds',q.total_bounds)
h=pd.read_csv(D/'hospitals.csv');h=h[(h.state=='PA')&(h.county_fips==42027)&(h.status=='OPEN')]
print('hosp rows',len(h),'duplicate ids',h.hospital_id.duplicated().sum(),'latlon bounds',h.latitude.min(),h.latitude.max(),h.longitude.min(),h.longitude.max())
print('CSV',pd.read_csv(W/'map_data.csv').to_dict(orient='records'))
print('png', (W/'map.png').stat().st_size,open(W/'map.png','rb').read(8))

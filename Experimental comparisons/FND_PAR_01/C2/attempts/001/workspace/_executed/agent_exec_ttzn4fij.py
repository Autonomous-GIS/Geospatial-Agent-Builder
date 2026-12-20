import os,pathlib,pyogrio,pandas as pd,geopandas as gpd
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); p=r/'roads_tx.gpkg'
info=pyogrio.read_info(p,layer='roads'); print({k:info.get(k) for k in ['crs','encoding','fields','dtypes','features','total_bounds','geometry_type']})
h=pd.read_csv(r/'hospitals.csv',dtype={'hospital_id':str,'county_fips':str})
x=h[(h.state.eq('TX'))&(h.county.str.casefold().eq('travis'))&(h.status.str.upper().eq('OPEN'))]
print('hospital count filtered',len(x)); print(x[['hospital_id','name','county_fips','latitude','longitude','status','type','source']].to_string(index=False))
c=gpd.read_file(r/'counties.geojson'); t=c[(c.STATEFP=='48')&(c.COUNTYFP=='453')]
print('Travis area',len(t),t[['GEOID','NAME','CENSUSAREA']].to_dict('records'), 'bounds',t.total_bounds)

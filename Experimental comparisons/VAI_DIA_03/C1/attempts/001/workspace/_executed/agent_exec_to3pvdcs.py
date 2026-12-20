import geopandas as gpd,os
D=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(os.path.join(D,'counties.geojson')); t=gpd.read_file(os.path.join(D,'tracts_fl.gpkg'))
c=c[c.GEOID=='12086'].to_crs('EPSG:5070'); t=t[(t.STATEFP=='12')&(t.COUNTYFP=='086')].to_crs('EPSG:5070'); county=c.geometry.iloc[0]
t['outside']=t.geometry.map(lambda g:g.difference(county).area/1e6); t['inside']=t.geometry.map(lambda g:g.intersection(county).area/1e6); t['area']=t.geometry.area/1e6
print(t.sort_values('outside',ascending=False)[['GEOID','NAME','outside','area','inside']].head(15).to_string(index=False,float_format=lambda x:f'{x:.2f}'))
print('any outside', (t.outside>1e-8).sum(),'county footprint coverage affected by tracts?',sum(t.inside>0))
print('largest county mismatch polygon len',len(county.exterior.coords))
print('out features % by area',t.outside.sum()/t.area.sum()*100)

import os,pandas as pd, geopandas as gpd
b=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(b+'/hospitals.csv'); c=gpd.read_file(b+'/counties.geojson'); t=gpd.read_file(b+'/tracts_pa.gpkg')
print('h status/state counts',h.groupby(['state','status']).size().unstack(fill_value=0).to_string())
print('PA open',len(h[(h.state=='PA')&(h.status=='OPEN')]))
print('Centre matching',h[(h.state=='PA')&(h.county.str.upper()=='CENTRE')].to_string(index=False))
print('centre county shape',c[(c.STATEFP=='42')&(c.NAME.str.lower()=='centre')][['GEOID','NAME','geometry']].to_string(index=False))
print('tract columns:',t.columns.tolist(),'rows',len(t)); print(t.dtypes); print(t.head(2)[[x for x in t.columns if x!='geometry']].to_string(index=False))
print('tract county fips counts',t.columns)
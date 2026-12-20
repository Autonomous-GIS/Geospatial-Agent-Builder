import os,pandas as pd, geopandas as gpd
r=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(r+'/tracts_pa.gpkg'); t['GEOID']=t.GEOID.astype(str)
print(t[t.COUNTYFP=='027'].shape, t[t.COUNTYFP=='027'][['GEOID','NAMELSAD']].head())
h=pd.read_csv(r+'/hospitals.csv'); print('PA hospitals',h[h.state=='PA'].shape, h[h.state=='PA'].status.value_counts(dropna=False).head())
print(h[(h.state=='PA') & h.county.str.contains('Centre',case=False,na=False)][['name','county','status','latitude','longitude']].to_string(index=False))

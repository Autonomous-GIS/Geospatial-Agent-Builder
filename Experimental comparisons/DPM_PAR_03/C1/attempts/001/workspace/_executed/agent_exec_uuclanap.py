import os,pandas as pd,geopandas as gpd
r=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(os.path.join(r,'acs_az.csv'),dtype='string').fillna(pd.NA); g=gpd.read_file(os.path.join(r,'tracts_az.gpkg')); p=a[(a.state=='04')&(a.county=='021')].copy(); q=g[(g.STATEFP=='04')&(g.COUNTYFP=='021')].copy()
print('pinal ACS',len(p),'geo',len(q)); print('geo unique',q.GEOID.nunique(),'acs geoid dup',p.GEOID.duplicated().sum(),'component dup',p.duplicated(['state','county','tract']).sum())
p['component_geoid']=p.state+p.county+p.tract
p['agree']=p.GEOID==p.component_geoid
print('component agrees',p.agree.value_counts().to_dict())
print('disagreements')
print(p.loc[~p.agree,['NAME','state','county','tract','GEOID','component_geoid']].to_string(index=False))
print('ID geo missing vs ACS geoid'); print('geo-not-acs', sorted(set(q.GEOID)-set(p.GEOID))); print('acs-not-geo', sorted(set(p.GEOID)-set(q.GEOID))); print('component-not-geo',sorted(set(p.component_geoid)-set(q.GEOID)))
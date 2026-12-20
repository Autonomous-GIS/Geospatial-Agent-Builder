import os,pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for f in ['pm25_2024_eligible_monitors.gpkg','pm25_screen_grid.gpkg']:
 g=gpd.read_file(os.path.join(D,f)); print('\n',f,'rows',len(g),'crs',g.crs,'bounds',g.total_bounds,'columns',list(g.columns)); print(g.head(5).drop(columns='geometry').to_string(index=False)); print('geom',g.geom_type.value_counts().to_dict())
 if 'state' in [x.lower() for x in g.columns]: print(g[[c for c in g.columns if 'state' in c.lower()]].value_counts().head(20))
c=pd.read_csv(os.path.join(D,'epa_pm25_2024_panjny_candidate_rows.csv'))
print('\ncandidate records',c.shape,'unique sites',c.site_key.nunique(),'states',c['State Name'].value_counts().to_dict(),'durations',c['Sample Duration'].value_counts().to_dict(),'std',c['Pollutant Standard'].value_counts().to_dict(),'completeness',c['Completeness Indicator'].value_counts(dropna=False).to_dict())
print('candidate site counts state',c.groupby('State Name').site_key.nunique().to_dict())
print('\nmethods file')
m=pd.read_csv(os.path.join(D,'epa_2024_interpolation_methods.csv')); print(m.shape,list(m.columns)); print(m.to_string(index=False))
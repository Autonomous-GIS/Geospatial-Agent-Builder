import os,json,sqlite3
from pathlib import Path
import geopandas as gpd, pandas as pd, numpy as np
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
for fn in ['park_property_area_nta.gpkg','park_space_draft_map.gpkg']:
 p=D/fn; con=sqlite3.connect(p)
 print('\n',fn, 'tables',pd.read_sql_query("select name,sql from sqlite_master where type='table'",con).iloc[:,0].tolist())
 print('metadata',pd.read_sql_query("select * from gpkg_contents",con).to_dict('records'))
 con.close()
g=gpd.read_file(D/'park_property_area_nta.gpkg')
d=gpd.read_file(D/'park_space_draft_map.gpkg')
print('features',len(g), 'unique NTA',g.nta2020.nunique(),len(d),d.nta2020.nunique())
print('boro counts',g.groupby('boroname').size().to_dict())
print('fields checks')
print(g[['park_property_m2','park_property_fraction','shape_area','total_population_estimate','age65_share_pct']].describe(percentiles=[.1,.25,.5,.75,.9]).to_string())
print('fraction consistency: park fraction / m2', (g.park_property_m2/g.park_property_fraction).describe().to_dict())
print('source fraction [0-1]',g.park_property_fraction.min(),g.park_property_fraction.max())
print('draft equality merge')
m=g.merge(d,on='nta2020',suffixes=('_source','_draft'),how='outer',indicator=True)
print(m._merge.value_counts().to_dict(), 'value mismatches', np.sum(~np.isclose(m.park_property_m2,m.mapped_park_area,equal_nan=True)))
print('borough key info',g[['boroname','borocode','countyfips','ntatype']].drop_duplicates().sort_values(['boroname']).to_string(index=False))
for b in ['Brooklyn','Queens','Bronx']:
 s=g[g.boroname==b]
 print('\n',b,'n',len(s),'sum park m2',s.park_property_m2.sum(),'avg fraction',s.park_property_fraction.mean(),'median',s.park_property_fraction.median(),'population coverage',s.total_population_estimate.sum())
 print('minmax',s.loc[s.park_property_fraction.idxmin(),['ntaname','park_property_fraction','park_property_m2']].to_dict(),s.loc[s.park_property_fraction.idxmax(),['ntaname','park_property_fraction','park_property_m2']].to_dict())

import geopandas as gpd,pandas as pd,numpy as np,os,libpysal
from libpysal.weights import Queen,Rook
base=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(base+'/acs_pa.csv',dtype={'GEOID':str}); geo=gpd.read_file(base+'/tracts_pa.gpkg'); geo['GEOID']=geo.GEOID.astype(str)
d=df[df.GEOID.str.startswith('42027')].copy(); d['poverty_rate']=d.below_poverty_est/d.poverty_universe_est.replace(0,np.nan)
print('zero denominator rows',d[d.poverty_universe_est==0][['GEOID','NAME','poverty_universe_est','below_poverty_est']].to_dict('records'))
sub=geo[geo.GEOID.isin(d.GEOID)].merge(d[['GEOID','poverty_rate','poverty_universe_est','below_poverty_est']],on='GEOID',validate='one_to_one')
sub=sub[sub.poverty_rate.notna()].copy().sort_values('GEOID').reset_index(drop=True)
print('units',len(sub),'missing join?',len(set(d.GEOID)-set(geo.GEOID)),'rate range',sub.poverty_rate.min(),sub.poverty_rate.max())
for cls in [Queen,Rook]:
 w=cls.from_dataframe(sub,ids='GEOID'); print(cls.__name__,w.n,'islands',w.islands,'card',min(w.cardinalities.values()),np.mean(list(w.cardinalities.values())),max(w.cardinalities.values()),'components',len(set(w.component_labels)))
